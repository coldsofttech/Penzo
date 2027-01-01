"""Money in and out, in total or broken down."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import datetime as dt

    from penzo.families import FamilySession

    from .._model import MoneyFlow

__all__: list[str] = []

_PRO = ("month", "category", "merchant")
_BREAKDOWNS = (None, "account", "institution", *_PRO)
# The key of cash held with no bank, apart from other accounts with none and any bank's name.
_CASH = "\0cash"


def _grouping(by: str | None, month_start: int = 1) -> tuple[Any, Any, Any]:
    """Return what to group by: its key, its label, and the joins it needs."""
    from sqlalchemy import func, literal
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from .._query._filters import _uncategorised

    if by == "month":
        # Moved back, the family's first day of a month falls on the 1st.
        month = func.strftime("%Y-%m", _TxnRow.date, f"-{month_start - 1} days")
        return month, month, None
    if by == "merchant":
        name = func.coalesce(_TxnRow.merchant, "")
        return func.lower(name), func.max(name), None
    if by == "category":
        parent = aliased(_CategoryRow)
        chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
        joins = (
            (_CategoryRow, _CategoryRow.id == chosen),
            (parent, parent.id == _CategoryRow.parent_id),
        )
        key = func.coalesce(parent.id, _CategoryRow.id)
        return key, func.max(func.coalesce(parent.name, _CategoryRow.name)), joins
    if by in ("account", "institution"):
        return _TxnRow.account_id, _TxnRow.account_id, None
    return literal(""), literal(""), None


def _within(category_id: str) -> Any:
    """Return the condition for money filed on a category or its subcategories."""
    from sqlalchemy import func, or_, select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    from .._query._filters import _uncategorised

    within = select(_CategoryRow.id).where(
        or_(_CategoryRow.id == category_id, _CategoryRow.parent_id == category_id)
    )
    return func.coalesce(_TxnLineRow.category_id, _uncategorised()).in_(within)


def _money(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
    by: str | None,
    category_id: str | None = None,
    account_id: str | None = None,
) -> tuple[MoneyFlow, ...]:
    """Sum money in and out by currency, and by ``by`` when given."""
    from sqlalchemy import case, func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._errors import TransactionError, TransactionLimitError
    from .._model import MoneyFlow
    from .._query._read import _accounts
    from .._query._totals import _counted, _money_in, _money_out, _scoped

    if by not in _BREAKDOWNS:
        raise TransactionError("Unknown breakdown")
    if by in _PRO and not family._families._money_breakdowns():
        raise TransactionLimitError("Money by month, category and merchant needs Pro.")
    accounts = _accounts(family, everyone)
    key, label, joins = _grouping(by, family.month_start_day if by == "month" else 1)
    amount = _TxnRow.amount_minor
    conditions = [_counted(family, everyone)]
    if date_from is not None:
        conditions.append(_TxnRow.date >= date_from)
    if date_to is not None:
        conditions.append(_TxnRow.date <= date_to)
    if category_id is not None:
        conditions.append(_within(category_id))
    if account_id is not None:
        conditions.append(_TxnRow.account_id == account_id)
    query = select(
        _TxnRow.currency,
        key,
        label,
        func.sum(case((_money_in(), amount), else_=0)),
        func.sum(case((_money_out(), -amount), else_=0)),
    ).select_from(_TxnRow)
    query = _scoped(query, list(accounts), conditions)
    for table, on in joins or ():
        query = query.outerjoin(table, on)
    query = query.group_by(_TxnRow.currency, key) if by else query.group_by(_TxnRow.currency)
    with family._sessions()() as session:
        rows = [tuple(row) for row in session.execute(query)]
    totals: dict[tuple[str, str], list[Any]] = {}
    for currency, found, name, money_in, money_out in rows:
        if by in ("account", "institution"):
            account = accounts[found]
            if by == "account":
                name = account.name
            else:
                name = account.institution or ("Cash" if account.type == "cash" else "")
                found = account.institution or (_CASH if account.type == "cash" else "")
        total = totals.setdefault((currency, found or ""), [name or "", 0, 0])
        total[1] += money_in
        total[2] += money_out
    return tuple(MoneyFlow(*group, *total) for group, total in sorted(totals.items()))
