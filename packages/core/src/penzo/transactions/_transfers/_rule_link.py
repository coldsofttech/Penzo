"""Linking the two sides of a transfer a rule asks for."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _pair_existing(
    family: FamilySession, session: Session, row: Any, line: Any, account_id: str
) -> None:
    """Link ``row`` to the same money in another account of the profile, if it is there.

    Nothing is added: the other side comes from its own statement, and takes the category
    the rule gave ``line``.
    """
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import (
        _AccountRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo._db._vault_migrations._tables._link_tables import _PairedRow
    from penzo.data._helpers import new_id

    account = session.get(_AccountRow, account_id)
    if account is None or account.profile_id != family.profile_id or account_id == row.account_id:
        return
    window = timedelta(days=family.transactions.transfer_days())
    other = session.scalars(
        select(_TxnRow)
        .where(
            _TxnRow.account_id == account_id,
            _TxnRow.amount_minor == -row.amount_minor,
            _TxnRow.currency == row.currency,
            _TxnRow.transfer_id.is_(None),
            _TxnRow.deleted_at.is_(None),
            _TxnRow.date.between(row.date - window, row.date + window),
        )
        .order_by(_TxnRow.date)
    ).first()
    if other is None:
        return
    link = new_id()
    other_line = session.scalars(select(_TxnLineRow).where(_TxnLineRow.txn_id == other.id)).one()
    for side in (row, other):
        side.transfer_id = link
        side.merchant = None
    other_line.category_id = line.category_id
    other_line.reason = line.reason
    session.add(_PairedRow(transfer_id=link))
