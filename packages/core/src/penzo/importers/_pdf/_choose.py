"""Picking which section's table to read."""

from __future__ import annotations

__all__: list[str] = []

_Found = tuple[list[str], list[list[str]]]


def _chosen(tables: dict[str, _Found], section: str | None) -> _Found:
    """Return the table of ``section``, or of the only section that has rows.

    Raises:
        SectionRequiredError: If several have rows and ``section`` names none of them.
    """
    from .._errors import SectionRequiredError

    filled = {name: table for name, table in tables.items() if table[1]}
    if section in filled:
        return filled[section]
    if len(filled) > 1:
        raise SectionRequiredError("Choose which account in the file to import.", list(filled))
    return next(iter(filled.values()), ([], []))
