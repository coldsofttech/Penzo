"""The icons the add-ons add to the free ones."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.family._session import FamilySession
    from penzo.icons import IconInfo

__all__: list[str] = []


def _added_icons(family: FamilySession) -> dict[str, IconInfo]:
    """Return the add-on icons by name. A malformed entry, or a free name, is left out."""
    from penzo.icons import IconInfo, is_icon

    added = {}
    for entry in family._families._addon_entries("icons"):
        try:
            name = str(entry["name"])
            words = tuple(map(str, entry["categories"])), tuple(map(str, entry["tags"]))
        except (KeyError, TypeError):
            continue
        if not is_icon(name):
            added[name] = IconInfo(name, *words, True)
    return added
