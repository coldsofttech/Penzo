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
    from pathlib import Path
    from typing import Any


def _show_ready(line: str) -> None:
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def _note(text: str) -> None:
    """Show a message without touching stdout, which only carries the address."""
    sys.stderr.write(text + "\n")
    sys.stderr.flush()


def _demo_notice(data: dict[str, Any] | None, data_file: Path | None) -> str:
    """Return what ``--demo data`` says about its sample data."""
    if data is None:
        from penzo_desktop._settings import _DEMO_FILE

        return (
            f"No demo data file, starting empty: create {_DEMO_FILE} in this folder, "
            "or pass --data-file."
        )
    from penzo_desktop._demo import _sign_in_hint

    return f"{_sign_in_hint(data)}\nDemo data: {data_file}"


def main(argv: Sequence[str] | None = None) -> int:
    """Run the UI and return the exit code."""
    import argparse
    from contextlib import nullcontext
    from pathlib import Path

    from penzo_desktop._addons_folder import _add_addons_folder
    from penzo_desktop._app import _run_ui
    from penzo_desktop._demo import _demo_data, _DemoDataError, _find_data_file, _read_data_file
    from penzo_desktop._errors import _UiUnavailableError
    from penzo_desktop._settings import _DEMO_FILE

    parser = argparse.ArgumentParser(prog="penzo-desktop", description="Open the app.")
    parser.add_argument("--version", action="version", version=f"penzo-desktop {__version__}")
    parser.add_argument(
        "--activate-license", metavar="FILE", help="install a licence file and exit"
    )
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
        help="use a temporary folder that is deleted on exit; 'data' adds your sample data",
    )
    parser.add_argument(
        "--data-file",
        type=Path,
        metavar="<path>",
        help=f"sample data for --demo data (default: {_DEMO_FILE} in this folder, if any)",
    )
    args = parser.parse_args(argv)
    if args.data_file is not None and args.demo != "data":
        parser.error("--data-file needs --demo data")
    _add_addons_folder()
    if args.activate_license is not None:
        from penzo_desktop._activate import _activate_license

        activated, message = _activate_license(args.activate_license)
        stream = sys.stdout if activated else sys.stderr
        # The windowed app has no streams unless the caller supplies them.
        if stream is not None:
            stream.write(message + "\n")
            stream.flush()
        return 0 if activated else 1
    try:
        wants_data = args.demo == "data"
        data_file = _find_data_file(args.data_file) if wants_data else None
        data = _read_data_file(data_file) if data_file else None
        with _demo_data(data) if args.demo else nullcontext():
            if wants_data:
                # stderr, so the address stays the only line on stdout.
                _note(_demo_notice(data, data_file))
            _run_ui(
                dev=args.dev,
                window=not args.no_window,
                on_ready=_show_ready if args.no_window else None,
            )
    except (_UiUnavailableError, _DemoDataError) as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
