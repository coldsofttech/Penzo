"""What was spent in each category, or in each subcategory of one."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import datetime as dt

    from sqlalchemy.orm import InstrumentedAttribute
    from sqlalchemy.sql import ColumnElement

    from penzo.families import FamilySession

    from .._model import CategorySpending

__all__: list[str] = []


def _spending(
    family: FamilySession,
    date_from: dt.date | None,
    date_to: dt.date | None,
    everyone: bool,
    category_id: str | None = None,
) -> tuple[CategorySpending, ...]:
    """Sum money out by currency and category, the largest first.

    Categories are top-level ones, or those within ``category_id`` when given.
    """
    from sqlalchemy import func, or_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from .._model import CategorySpending
    from .._query._filters import _uncategorised
    from .._query._read import _accounts
    from .._query._totals import _counted, _money_out, _scoped

    parent = aliased(_CategoryRow)
    top_id: ColumnElement[str] | InstrumentedAttribute[str] = func.coalesce(
        parent.id, _CategoryRow.id
    )
    top_name: ColumnElement[str] | InstrumentedAttribute[str] = func.coalesce(
        parent.name, _CategoryRow.name
    )
    spent = -func.sum(_TxnRow.amount_minor)
    conditions = [_money_out(), _counted(family, everyone)]
    if date_from is not None:
        conditions.append(_TxnRow.date >= date_from)
    if date_to is not None:
        conditions.append(_TxnRow.date <= date_to)
    chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
    if category_id is not None:
        # Money filed on the category itself keeps the category's own id and name.
        top_id, top_name = _CategoryRow.id, _CategoryRow.name
        within = select(_CategoryRow.id).where(
            or_(_CategoryRow.id == category_id, _CategoryRow.parent_id == category_id)
        )
        conditions.append(chosen.in_(within))
    query = select(_TxnRow.currency, top_id, top_name, spent).select_from(_TxnRow)
    query = _scoped(query, list(_accounts(family, everyone)), conditions)
    query = query.outerjoin(_CategoryRow, _CategoryRow.id == chosen)
    query = query.outerjoin(parent, parent.id == _CategoryRow.parent_id)
    query = query.group_by(_TxnRow.currency, top_id, top_name)
    query = query.order_by(_TxnRow.currency, spent.desc(), top_name)
    with family._sessions()() as session:
        return tuple(CategorySpending(*row) for row in session.execute(query))
