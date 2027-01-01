"""A transfer's fee, kept as its own entry linked to the side that sends.

The entry only records the fee: the sending amount already includes it, so the entry is left
out of balances and totals. It is the only place the fee is stored.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

__all__: list[str] = []

_DESCRIPTION = "FX fee"


def _entry(session: Session, sender_id: str) -> Any:
    """Return the fee entry of a transaction, or None."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    query = select(_TxnRow).where(_TxnRow.fee_of_id == sender_id, _TxnRow.deleted_at.is_(None))
    return session.scalar(query)


def _current(session: Session, row: Any) -> int:
    entry = _entry(session, row.id)
    return 0 if entry is None else -int(entry.amount_minor)


def _current_fee(session: Session, row: Any, other: Any) -> int:
    """Return the transfer's fee, whichever side it is linked to."""
    return _current(session, row) or _current(session, other)


def _remove_fee(session: Session, row: Any) -> None:
    from penzo.data._helpers import utc_now

    entry = _entry(session, row.id)
    if entry is not None:
        entry.deleted_at = utc_now()


def _save(session: Session, sender: Any, fee: int) -> bool:
    """Make the sender's fee entry match, and say whether it changed."""
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.data._helpers import new_id, utc_now

    from ._transfer_categories import _fee_category

    entry = _entry(session, sender.id)
    if not fee:
        _remove_fee(session, sender)
        return entry is not None
    values = {"account_id": sender.account_id, "date": sender.date, "amount_minor": -fee}
    if entry is None:
        entry = _TxnRow(
            id=new_id(),
            created_at=utc_now(),
            description=_DESCRIPTION,
            currency=sender.currency,
            fee_of_id=sender.id,
            **values,
        )
        session.add(entry)
        session.flush()
        session.add(
            _TxnLineRow(
                id=new_id(),
                txn_id=entry.id,
                amount_minor=-fee,
                currency=sender.currency,
                category_id=_fee_category(),
            )
        )
        return True
    changed = {k: v for k, v in values.items() if getattr(entry, k) != v}
    for name, value in changed.items():
        setattr(entry, name, value)
    if "amount_minor" in changed:
        line = session.query(_TxnLineRow).filter(_TxnLineRow.txn_id == entry.id).one()
        line.amount_minor = -fee
    return bool(changed)


def _place_fee(session: Session, row: Any, other: Any, given: int | None) -> bool:
    """Link the fee to the side that sends, whichever side it was entered on.

    Say whether the sending side's entry changed.
    """
    from .._errors import TransactionError

    sender, receiver = (row, other) if row.amount_minor < 0 else (other, row)
    fee = given if given is not None else _current_fee(session, row, other)
    if fee and fee >= -sender.amount_minor:
        raise TransactionError("The fee must be less than the amount sent.")
    _remove_fee(session, receiver)
    return _save(session, sender, fee)
