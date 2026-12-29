"""How each account's balance moved over a period. Pro."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from penzo.families import FamilySession

    from .._model import Account

__all__ = ["BalancePoint", "BalanceTrend"]

# Enough to draw a small line; more days than this are thinned out evenly.
_POINTS = 60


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
    """Return the trend of each open account that has an opening balance within the period."""
    from datetime import date

    from .._errors import AccountLimitError

    if not family._families._money_breakdowns():
        raise AccountLimitError("Balance trends need Pro.")
    accounts = [
        each
        for each in family.accounts.list(everyone=everyone)
        if each.opening_date is not None and each.opening_balance_minor is not None
    ]
    moved = _movements(family, [each.id for each in accounts])
    today = date.today()
    found = []
    for account in accounts:
        points = _points(account, moved.get(account.id, []), date_from, date_to, today)
        if points:
            found.append(BalanceTrend(account.id, account.currency, points))
    return tuple(found)


def _movements(family: FamilySession, account_ids: list[str]) -> dict[str, list[tuple[date, int]]]:
    """Return what each account moved on each day after its opening balance, oldest first."""
    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow

    query = (
        select(_TxnRow.account_id, _TxnRow.date, func.sum(_TxnRow.amount_minor))
        .join(_AccountRow, _AccountRow.id == _TxnRow.account_id)
        .where(
            _TxnRow.account_id.in_(account_ids),
            _TxnRow.date > _AccountRow.opening_date,
            _TxnRow.currency == _AccountRow.currency,
            _TxnRow.deleted_at.is_(None),
            _TxnRow.fee_of_id.is_(None),
        )
        .group_by(_TxnRow.account_id, _TxnRow.date)
        .order_by(_TxnRow.date)
    )
    moved: dict[str, list[tuple[date, int]]] = {}
    with family._sessions()() as session:
        for account_id, day, amount in session.execute(query):
            moved.setdefault(account_id, []).append((day, amount))
    return moved


def _points(
    account: Account,
    moved: list[tuple[date, int]],
    date_from: date | None,
    date_to: date | None,
    today: date,
) -> tuple[BalancePoint, ...]:
    """Return the balance at the start, after each day that moved, and at the end.

    The start is the end of the day before ``date_from``, but never before the opening
    balance, as what the account held earlier is not known.
    """
    from datetime import timedelta

    opened = account.opening_date
    assert opened is not None  # noqa: S101
    assert account.opening_balance_minor is not None  # noqa: S101
    start = opened
    if date_from is not None and date_from > opened:
        start = date_from - timedelta(days=1)
    end = date_to or max([today, *(day for day, _ in moved[-1:])])
    if end < start:
        return ()
    balance = account.opening_balance_minor + sum(amount for day, amount in moved if day <= start)
    points = [BalancePoint(start, balance)]
    for day, amount in moved:
        if start < day <= end:
            balance += amount
            points.append(BalancePoint(day, balance))
    if points[-1].date != end:
        points.append(BalancePoint(end, balance))
    if len(points) <= _POINTS:
        return tuple(points)
    step = (len(points) - 1) / (_POINTS - 1)
    return tuple(points[round(index * step)] for index in range(_POINTS))
