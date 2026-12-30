"""How each account's balance moved over a period. The reporting add-on works it out."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from penzo.families import FamilySession

__all__ = ["BalancePoint", "BalanceTrend"]


@dataclass(frozen=True)
class BalancePoint:
    """What an account held at the end of a day."""

    date: date
    balance_minor: int = field(repr=False)


@dataclass(frozen=True)
class BalanceTrend:
    """One account's balance over a period, oldest first."""

    account_id: str
    currency: str
    points: tuple[BalancePoint, ...]


def _trends(
    family: FamilySession, date_from: date | None, date_to: date | None, everyone: bool
) -> tuple[BalanceTrend, ...]:
    """Ask the licensed add-on for the trend of each open account."""
    from penzo.addons._asked import _hook

    from .._errors import AccountLimitError

    ask = _hook(family, "balance_trends")
    if ask is not None and family._families._money_breakdowns():
        return tuple(ask(family, date_from, date_to, everyone))
    raise AccountLimitError("Balance trends need Pro.")
