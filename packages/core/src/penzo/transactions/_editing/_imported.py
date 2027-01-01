"""What one statement import still holds."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

__all__ = ["ImportedStatement"]


@dataclass(frozen=True)
class ImportedStatement:
    """The statement a transaction came from, as removing it would find it.

    Attributes:
        file_name: The name it was imported under.
        imported_at: When it was imported, in UTC.
        rows: The transactions from it that are left.
        edited: How many of those have your own category, description or note.
        amount_minor: Their sum, in minor units of ``currency``.
        currency: The currency of the rows.
    """

    file_name: str = field(repr=False)
    imported_at: datetime
    rows: int
    edited: int
    amount_minor: int = field(repr=False)
    currency: str
