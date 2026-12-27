"""What may change about a shipped merchant."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _check_only_category(row: Any, **details: object) -> None:
    """Refuse a change to a shipped merchant's details. ``...`` marks one left out."""
    for field, value in details.items():
        if value is not ... and value != getattr(row, field):
            from penzo.categories._errors import CategoryError

            raise CategoryError("Only the category of a merchant Penzo ships can be changed.")
