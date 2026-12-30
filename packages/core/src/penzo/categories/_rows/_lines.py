"""Finding and moving what points at a category."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

    from sqlalchemy.orm import Session

__all__: list[str] = []


def _linked(session: Session, table: Any, ids: set[str]) -> list[Any]:
    """Return every profile's rows that point at one of the categories."""
    from sqlalchemy import select

    query = select(table).where(table.category_id.in_(ids), table.deleted_at.is_(None))
    return list(session.scalars(query))


def _move_lines(session: Session, category_ids: set[str], into: str) -> None:
    """Give every transaction in the categories another one."""
    from sqlalchemy import update

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    session.execute(
        update(_TxnLineRow)
        .where(_TxnLineRow.category_id.in_(category_ids))
        .values(category_id=into)
    )


def _repoint(session: Session, ids: set[str], into: str) -> None:
    """Point the categories' rules, merchants and transactions at another one."""
    from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow

    for table in (_RuleRow, _MerchantRow):
        for linked in _linked(session, table, ids):
            linked.category_id = into
    _move_lines(session, ids, into)
