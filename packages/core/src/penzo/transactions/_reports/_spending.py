"""What was spent in each category, in each subcategory of one, or at each merchant."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import datetime as dt

    from sqlalchemy.orm import InstrumentedAttribute
    from sqlalchemy.sql import ColumnElement

    from penzo.families import FamilySession

    from .._model import CategorySpending, MerchantSpending

__all__: list[str] = []


def _spent(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
    columns: tuple[Any, ...],
    extra: tuple[Any, ...] = (),
) -> Any:
    """Return a query for the money out in the period, by currency and ``columns``."""
    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._query._read import _accounts
    from .._query._totals import _counted, _money_out, _scoped

    conditions = [_money_out(), _counted(family, everyone), *extra]
    if date_from is not None:
        conditions.append(_TxnRow.date >= date_from)
    if date_to is not None:
        conditions.append(_TxnRow.date <= date_to)
    spent = -func.sum(_TxnRow.amount_minor)
    query = select(_TxnRow.currency, *columns, spent).select_from(_TxnRow)
    return _scoped(query, list(_accounts(family, everyone)), conditions)


def _spending(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
    category_id: str | None = None,
    merchant: str | None = None,
) -> tuple[CategorySpending, ...]:
    """Sum money out by currency and category, the largest first.

    Categories are top-level ones, or those within ``category_id`` when given.
    ``merchant`` keeps only that merchant's money, or with "" the money naming none.
    """
    from sqlalchemy import func, literal, or_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from .._model import CategorySpending
    from .._query._filters import _uncategorised

    parent = aliased(_CategoryRow)
    top_id: ColumnElement[str] | InstrumentedAttribute[str] = func.coalesce(
        parent.id, _CategoryRow.id
    )
    top_name: ColumnElement[str] | InstrumentedAttribute[str] = func.coalesce(
        parent.name, _CategoryRow.name
    )
    chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
    conditions = []
    if merchant is not None:
        named = func.lower(func.coalesce(_TxnRow.merchant, ""))
        conditions.append(named == func.lower(literal(merchant)))
    if category_id is not None:
        # Money filed on the category itself keeps the category's own id and name.
        top_id, top_name = _CategoryRow.id, _CategoryRow.name
        within = select(_CategoryRow.id).where(
            or_(_CategoryRow.id == category_id, _CategoryRow.parent_id == category_id)
        )
        conditions.append(chosen.in_(within))
    query = _spent(family, date_from, date_to, everyone, (top_id, top_name), tuple(conditions))
    query = query.outerjoin(_CategoryRow, _CategoryRow.id == chosen)
    query = query.outerjoin(parent, parent.id == _CategoryRow.parent_id)
    query = query.group_by(_TxnRow.currency, top_id, top_name)
    # Money out is negative, so the smallest sum is the largest amount spent.
    query = query.order_by(_TxnRow.currency, func.sum(_TxnRow.amount_minor), top_name)
    with family._sessions()() as session:
        return tuple(CategorySpending(*row) for row in session.execute(query))


def _merchant_spending(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
) -> tuple[MerchantSpending, ...]:
    """Sum money out by currency and merchant, whatever its case, the largest first."""
    from sqlalchemy import func

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._model import MerchantSpending

    name = func.coalesce(_TxnRow.merchant, "")
    query = _spent(family, date_from, date_to, everyone, (func.max(name),))
    query = query.group_by(_TxnRow.currency, func.lower(name))
    query = query.order_by(_TxnRow.currency, func.sum(_TxnRow.amount_minor), func.lower(name))
    with family._sessions()() as session:
        return tuple(MerchantSpending(*row) for row in session.execute(query))
