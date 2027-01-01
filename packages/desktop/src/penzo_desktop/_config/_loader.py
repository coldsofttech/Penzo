"""Read the desktop app's settings: TOML files beside this module, built into a compiled app."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

_CONFIG_DIR = Path(__file__).parent


@cache
def _load_config(name: str = "app.desktop.toml") -> dict[str, Any]:
    """Return the tables of the file ``name``, read once. Treat the result as read-only."""
    import tomllib

    table: dict[str, Any] = tomllib.loads(_read_text(name))
    return table


def _read_text(name: str) -> str:
    """Return the text of the file ``name``, from the binary when it was built in."""
    import importlib

    try:
        data = importlib.import_module(f"{__package__}._data")
    except ModuleNotFoundError:
        return (_CONFIG_DIR / name).read_text(encoding="utf-8")
    text: str = data._FILES[name]
    return text
