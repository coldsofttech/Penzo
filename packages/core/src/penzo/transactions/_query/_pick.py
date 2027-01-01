"""Choosing which lines a page holds, with no more joins than the order needs."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.accounts import Account

__all__: list[str] = []


def _matched(session: Session, account_ids: list[str], conditions: list[Any]) -> list[Any]:
    """Run costly conditions once, and return one that keeps the same lines.

    A search reads every row, and both the totals and the page need its result.
    """
    import json

    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from ._totals import _scoped

    query = select(_TxnLineRow.id).select_from(_TxnRow)
    found = list(session.scalars(_scoped(query, account_ids, conditions)))
    # One JSON value, so any number of ids stays within SQLite's limit on parameters.
    values = func.json_each(json.dumps(found)).table_valued("value")
    return [_TxnLineRow.id.in_(select(values.c.value))]


def _pick(
    session: Session,
    accounts: dict[str, Account],
    conditions: list[Any],
    *,
    sort: str,
    descending: bool,
    offset: int,
    limit: int,
) -> list[str]:
    """Return the line ids of one page, in order."""
    from sqlalchemy import func, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from ._filters import _uncategorised
    from ._sort import _order
    from ._totals import _scoped

    parent = aliased(_CategoryRow)
    query = select(_TxnLineRow.id).select_from(_TxnRow)
    query = _scoped(query, list(accounts), conditions)
    if sort in ("category", "subcategory"):
        chosen = func.coalesce(_TxnLineRow.category_id, _uncategorised())
        query = query.outerjoin(_CategoryRow, _CategoryRow.id == chosen)
        query = query.outerjoin(parent, parent.id == _CategoryRow.parent_id)
    order = (*_order(sort, accounts, _CategoryRow, parent), _TxnRow.id, _TxnLineRow.id)
    query = query.order_by(*(each.desc() if descending else each.asc() for each in order))
    return list(session.scalars(query.offset(offset).limit(limit)))
