"""What listing the transfers between your own accounts returns."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

__all__ = ["Transfer", "TransferRoute", "TransferSummary", "TransferTotal"]


@dataclass(frozen=True)
class Transfer:
    """Money moved from one account to another. ``id`` is the transaction that paid it out."""

    id: str
    date: date
    from_account_id: str
    from_account_name: str = field(repr=False)
    to_account_id: str
    to_account_name: str = field(repr=False)
    amount_minor: int = field(repr=False)
    currency: str


@dataclass(frozen=True)
class TransferTotal:
    """How much moved in one currency."""

    currency: str
    amount_minor: int = field(repr=False)


@dataclass(frozen=True)
class TransferRoute:
    """What moved from one account to another over the period."""

    from_account_id: str
    from_account_name: str = field(repr=False)
    to_account_id: str
    to_account_name: str = field(repr=False)
    currency: str
    amount_minor: int = field(repr=False)
    count: int


@dataclass(frozen=True)
class TransferSummary:
    """The latest transfers, the totals of the whole period, and with Pro the routes."""

    items: tuple[Transfer, ...]
    totals: tuple[TransferTotal, ...]
    routes: tuple[TransferRoute, ...] = ()
