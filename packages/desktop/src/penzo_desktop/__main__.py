"""Start the UI with ``penzo-desktop`` or ``python -m penzo_desktop``.

This is the one place in ``penzo_desktop`` that shows output and sets the exit code, so the rest of
the package stays free of both and the UI executable can be built from ``main``.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from penzo_desktop import __version__

if TYPE_CHECKING:
    from collections.abc import Sequence


def _show_ready(line: str) -> None:
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def main(argv: Sequence[str] | None = None) -> int:
    """Run the UI and return the exit code."""
    import argparse
    from contextlib import nullcontext

    from penzo_desktop._app import _run_ui
    from penzo_desktop._demo import _demo_data, _sign_in_hint
    from penzo_desktop._errors import _UiUnavailableError

    parser = argparse.ArgumentParser(prog="penzo-desktop", description="Open the app.")
    parser.add_argument("--version", action="version", version=f"penzo-desktop {__version__}")
    parser.add_argument(
        "--dev", action="store_true", help="run the Vite dev server for hot reload (needs Node)"
    )
    parser.add_argument(
        "--no-window",
        "--browser",
        dest="no_window",
        action="store_true",
        help="only serve and print the address, so a browser can be used",
    )
    parser.add_argument(
        "--demo",
        nargs="?",
        const="empty",
        choices=("empty", "data"),
        metavar="data",
        help="use a temporary folder that is deleted on exit; 'data' adds a sample family",
    )
    args = parser.parse_args(argv)
    seed = args.demo == "data"
    try:
        with _demo_data(seed=seed) if args.demo else nullcontext():
            if seed:
                # stderr, so the address stays the only line on stdout.
                sys.stderr.write(_sign_in_hint() + "\n")
            _run_ui(
                dev=args.dev,
                window=not args.no_window,
                on_ready=_show_ready if args.no_window else None,
            )
    except _UiUnavailableError as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
