"""Choices about the window that outlive a run, kept in the data folder.

The page cannot keep them itself: the webview is private and drops browser storage on close.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

_FILE_NAME = "desktop.json"
_THEMES = ("light", "dark")


def _preferences_file() -> Path:
    from penzo._db._paths import _default_data_dir
    from penzo_api.config import get_settings

    return (get_settings().data_dir or _default_data_dir()) / _FILE_NAME


def _read_theme() -> str:
    """Return the saved theme, or the first one when nothing usable is saved."""
    import json

    try:
        theme = json.loads(_preferences_file().read_text(encoding="utf-8"))["theme"]
    except (OSError, ValueError, KeyError, TypeError):
        return _THEMES[0]
    return theme if theme in _THEMES else _THEMES[0]


def _save_theme(theme: str) -> None:
    """Save the theme.

    Raises:
        ValueError: If the theme is not one of the known ones.
    """
    if theme not in _THEMES:
        raise ValueError("Unknown theme")
    import json

    path = _preferences_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"theme": theme}), encoding="utf-8")
