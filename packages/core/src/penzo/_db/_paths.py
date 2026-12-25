from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def _default_db_path() -> Path:
    """Return the default SQLite database file path based on the operating system.

    On Windows, uses %LOCALAPPDATA% or ~/AppData/Local.
    On macOS, uses ~/Library/Application Support.
    On Linux, uses $XDG_DATA_HOME or ~/.local/share.

    An empty or relative environment value is ignored, so the database never
    lands in the current folder.

    Returns:
        Path: The path to the default database file.
    """
    import sys

    if sys.platform == "win32":
        base = _data_dir("LOCALAPPDATA", "AppData", "Local")
    elif sys.platform == "darwin":
        base = _data_dir(None, "Library", "Application Support")
    else:
        base = _data_dir("XDG_DATA_HOME", ".local", "share")
    return base / "ColdSoft Technologies" / "Penzo" / "penzo.db"


def _data_dir(variable: str | None, *fallback: str) -> Path:
    """Return the absolute folder named by ``variable``, else ``fallback`` under home."""
    import os
    from pathlib import Path

    value = os.environ.get(variable, "") if variable else ""
    if value and Path(value).is_absolute():
        return Path(value)
    return Path.home().joinpath(*fallback)


__all__: list[str] = []
