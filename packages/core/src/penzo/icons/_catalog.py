"""Lists and searches the free icons."""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._model import IconInfo

__all__: list[str] = []


@cache
def _icons() -> dict[str, IconInfo]:
    from penzo._config import _ICONS_FILE, _load_table

    from ._model import IconInfo

    return {
        name: IconInfo(name, tuple(row["categories"]), tuple(row["tags"]), False)
        for name, row in _load_table(_ICONS_FILE, "icons").items()
    }


def list_icons() -> list[IconInfo]:
    """Return every free icon, in name order."""
    return list(_icons().values())


def is_icon(name: str) -> bool:
    """Say whether ``name`` is one of the free icons."""
    return name in _icons()


def search_icons(query: str, *, limit: int | None = None) -> list[IconInfo]:
    """Return the icons whose name or search words contain every word of ``query``."""
    words = query.casefold().split()
    found = []
    for icon in _icons().values():
        text = " ".join((icon.name, *icon.categories, *icon.tags)).casefold()
        if all(word in text for word in words):
            found.append(icon)
    return found[:limit]
