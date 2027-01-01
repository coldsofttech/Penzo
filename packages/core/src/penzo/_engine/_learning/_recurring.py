"""Newly added payments that an add-on finds recurring are filed where it says."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _file_recurring(
    family: FamilySession, session: Session, account_id: str, added: Sequence[str]
) -> None:
    """File the newly added payments that recur and that no rule placed. Earlier ones stay."""
    if not added or not family._families._detects_recurring():
        return
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo._engine._text._clean import _tidy
    from penzo.addons._asked import _asked
    from penzo.transactions._query._filters import _uncategorised

    paid = (
        select(_TxnRow, _TxnLineRow)
        .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
        .where(
            _TxnRow.account_id == account_id,
            _TxnRow.deleted_at.is_(None),
            _TxnRow.amount_minor < 0,
            _TxnRow.fee_of_id.is_(None),
        )
    )
    lines = {}
    payments = []
    for row, line in session.execute(paid):
        lines[row.id] = line
        payments.append(
            {
                "id": row.id,
                "merchant": _tidy(row.merchant or ""),
                "described": _tidy(row._bank_description or ""),
                "amount": row.amount_minor,
                "date": row.date,
            }
        )
    filed = _asked(family, "recurring_payments", payments, list(added)) or {}
    if not filed:
        return
    wanted = _CategoryRow.key.in_(set(filed.values()))
    query = select(_CategoryRow.key, _CategoryRow.id).where(
        wanted, _CategoryRow.deleted_at.is_(None)
    )
    targets = {each.key: each.id for each in session.execute(query)}
    unplaced = (None, _uncategorised())
    for each, key in filed.items():
        if key in targets and lines[each].category_id in unplaced:
            lines[each].category_id = targets[key]
