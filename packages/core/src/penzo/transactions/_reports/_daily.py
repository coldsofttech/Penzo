"""Money in and out of a filtered list, by day and currency."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.families import FamilySession

    from .._model import DailyTotals, TransactionFilter

__all__: list[str] = []


def _daily(
    family: FamilySession, wanted: TransactionFilter | None, everyone: bool
) -> tuple[DailyTotals, ...]:
    from sqlalchemy import and_, case, func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._currency import _held_currencies
    from .._model import DailyTotals, TransactionFilter
    from .._query._filters import _conditions
    from .._query._read import _accounts
    from .._query._totals import _counted, _money_in, _money_out, _scoped

    accounts = _accounts(family, everyone)
    conditions = _conditions(
        wanted or TransactionFilter(),
        _held_currencies(accounts.values()),
        family,
        everyone=everyone,
    )
    counted = _counted(family, everyone)
    amount = _TxnRow.amount_minor
    query = select(
        _TxnRow.date,
        _TxnRow.currency,
        func.sum(case((and_(counted, _money_in()), amount), else_=0)),
        func.sum(case((and_(counted, _money_out()), amount), else_=0)),
    ).select_from(_TxnRow)
    query = _scoped(query, list(accounts), conditions)
    query = query.group_by(_TxnRow.date, _TxnRow.currency).order_by(_TxnRow.date)
    with family._sessions()() as session:
        rows = session.execute(query).all()
    return tuple(DailyTotals(*row) for row in rows if row[2] or row[3])
