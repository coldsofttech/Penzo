"""What suggesting transfers returns."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import datetime as dt

__all__ = ["TransferSuggestion"]


@dataclass(frozen=True)
class TransferSuggestion:
    """Two entries that look like the two sides of one transfer. Nothing is linked yet.

    For another profile's account, ``to_account_name`` carries the owner's name and
    ``to_description`` is empty.
    """

    out_id: str
    in_id: str
    date: dt.date
    in_date: dt.date
    from_account_name: str = field(repr=False)
    to_account_name: str = field(repr=False)
    from_description: str = field(repr=False)
    to_description: str = field(repr=False)
    amount_minor: int = field(repr=False)
    currency: str
    card_payment: bool
    to_family: bool
