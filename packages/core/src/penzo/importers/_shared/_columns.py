"""Matching column headings, whatever their case."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .._model import ColumnMapping

__all__: list[str] = []


def _same_headings(one: Sequence[str], two: Sequence[str]) -> bool:
    return [name.casefold() for name in one] == [name.casefold() for name in two]


def _renamed(mapping: ColumnMapping, columns: Sequence[str]) -> ColumnMapping:
    """Return the mapping with its columns named as this file writes them."""
    from dataclasses import replace

    written = {name.casefold(): name for name in columns}
    fields = ("date", "description", "amount", "debit", "credit", "balance", "transaction_id")
    renamed: dict[str, Any] = {
        field: written[value.casefold()]
        for field in (*fields, "flag")
        if (value := getattr(mapping, field)) is not None and value not in columns
    }
    return replace(mapping, **renamed)
