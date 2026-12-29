"""Read the desktop app's settings, shipped as TOML files beside this module."""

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

    table: dict[str, Any] = tomllib.loads((_CONFIG_DIR / name).read_text(encoding="utf-8"))
    return table
