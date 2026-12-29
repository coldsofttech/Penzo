"""Turns a category row into what callers see, and checks what they choose."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.families import FamilySession

    from .._model import CategoryInfo

__all__: list[str] = []


def _check_icon(name: str, family: FamilySession, locked: frozenset[str]) -> str:
    """Return ``name`` if it is an icon the plan lets the family choose."""
    from penzo.icons import is_icon

    from .._errors import CategoryError, CategoryLimitError
    from .._plans._icons import _added_icons

    if not is_icon(name) and name not in _added_icons(family):
        raise CategoryError("Choose one of the listed icons.")
    if name in locked:
        raise CategoryLimitError("This icon needs Pro.")
    return name


def _to_info(row: Any) -> CategoryInfo:
    from .._model import CategoryInfo
    from .._type_enum import CategoryType

    return CategoryInfo(
        id=row.id,
        name=row.name,
        type=CategoryType(row.type),
        parent_id=row.parent_id,
        system=row.system,
        shared=row.owner_id is None,
        custom=row.key is None,
        icon=row.icon,
    )
