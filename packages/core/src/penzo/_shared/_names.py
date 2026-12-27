"""Cleaning the names people type."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__: list[str] = []


def _clean(value: object, label: str) -> str:
    """Clean a name by the same rules as a profile's name."""
    from penzo.categories._errors import CategoryError
    from penzo.family._errors import FamilyError
    from penzo.family._validate import _clean_name

    try:
        return _clean_name(value)
    except FamilyError as error:
        raise CategoryError(str(error).replace("Name", label, 1)) from None


def _check_unused(name: str, rows: Iterable[Any], label: str, excluding: str | None = None) -> None:
    """Refuse a name that one of ``rows`` already has, ignoring case."""
    from penzo.categories._errors import DuplicateCategoryError

    wanted = name.casefold()
    if any(row.name.casefold() == wanted and row.id != excluding for row in rows):
        raise DuplicateCategoryError(f"A {label.lower()} with this name already exists.")
