#!/usr/bin/env python3
"""Rewrite the command reference in packages/cli/docs/guides/cli.md from the Typer app.

The pre-commit hook runs this, and CI fails when it changes the file, so the guide always matches
the code.
Usage: uv run python packages/cli/scripts/update_cli_guide.py
"""

from __future__ import annotations

from pathlib import Path

_GUIDE = Path(__file__).resolve().parent.parent / "docs" / "guides" / "cli.md"
_START = "<!-- commands:start -->"
_END = "<!-- commands:end -->"


def _reference() -> str:
    """Return Typer's reference, without its title and with headings below the section's."""
    import os
    import subprocess
    import sys
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / "reference.md"
        subprocess.run(  # noqa: S603
            [
                sys.executable, "-m", "typer", "penzo_cli.cli", "utils", "docs",
                "--name", "penzo-cli", "--output", str(output),
            ],
            check=True,
            capture_output=True,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )  # fmt: skip
        lines = output.read_text(encoding="utf-8").strip().splitlines()[1:]
    return "\n".join(
        f"#{line}" if line.startswith("#") else line.rstrip().removeprefix("$ ") for line in lines
    ).strip()


def _main() -> None:
    guide = _GUIDE.read_text(encoding="utf-8")
    before, start, rest = guide.partition(_START)
    _, end, after = rest.partition(_END)
    if not start or not end:
        raise SystemExit(f"{_GUIDE} must contain {_START} and {_END}.")
    updated = f"{before}{start}\n\n{_reference()}\n\n{end}{after}"
    if updated != guide:
        _GUIDE.write_text(updated, encoding="utf-8", newline="\n")
        print(f"Updated {_GUIDE}")


if __name__ == "__main__":
    _main()
