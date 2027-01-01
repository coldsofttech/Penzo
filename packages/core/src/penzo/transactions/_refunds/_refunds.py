"""Keeping refunds and the payments they return in step."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.accounts import Account

    from .._model import Transaction

__all__: list[str] = []


def _refunded_of(payment_id: Any) -> Any:
    """The total linked back to a payment, as a scalar subquery."""
    from sqlalchemy import func, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    back = aliased(_TxnRow)
    query = (
        select(func.coalesce(func.sum(back.amount_minor), 0))
        .join(_RefundRow, _RefundRow.refund_id == back.id)
        .where(_RefundRow.payment_id == payment_id, back.deleted_at.is_(None))
    )
    return query.scalar_subquery()


def _line_of(session: Session, txn_id: str) -> Any:
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    return session.query(_TxnLineRow).filter(_TxnLineRow.txn_id == txn_id).one()


def _returns(session: Session, payment_id: str) -> list[Any]:
    """Return the links of a payment's refunds that are still there."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    query = (
        select(_RefundRow)
        .join(_TxnRow, _TxnRow.id == _RefundRow.refund_id)
        .where(_RefundRow.payment_id == payment_id, _TxnRow.deleted_at.is_(None))
    )
    return list(session.scalars(query))


def _check_refunds(session: Session, row: Any, line: Any) -> None:
    """Refuse a change that breaks a refund link, and carry a payment's category over."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    from .._errors import TransactionError

    session.flush()
    link = session.get(_RefundRow, row.id)
    if link is not None:
        payment = session.get_one(_TxnRow, link.payment_id)
        if line.category_id != _line_of(session, payment.id).category_id:
            raise TransactionError("A linked refund takes the payment's category.")
        _check_total(session, payment, row)
    returns = _returns(session, row.id)
    if returns:
        _check_total(session, row, row)
        for each in returns:
            _line_of(session, each.refund_id).category_id = line.category_id
    elif link is None:
        return
    if session.scalar(select(_TxnRow.transfer_id).where(_TxnRow.id == row.id)):
        raise TransactionError("Unlink the refund before making this a transfer.")


def _check_total(session: Session, payment: Any, changed: Any) -> None:
    from sqlalchemy import select

    from .._errors import TransactionError

    total = session.scalar(select(_refunded_of(payment.id)))
    if payment.amount_minor >= 0 or total > -payment.amount_minor or changed.amount_minor == 0:
        raise TransactionError("Refunds cannot be more than the payment. Unlink one first.")
    if changed.id != payment.id and changed.amount_minor < 0:
        raise TransactionError("A refund is money in. Unlink it first.")


def _unlink_refund(session: Session, link: Any) -> None:
    """Drop a link and give the refund its own category back."""
    _line_of(session, link.refund_id).category_id = link.category_id
    session.delete(link)


def _forget_refunds(session: Session, txn_id: str) -> None:
    """Drop every link of a transaction that is being deleted."""
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    link = session.get(_RefundRow, txn_id)
    if link is not None:
        session.delete(link)
    for each in _returns(session, txn_id):
        _unlink_refund(session, each)


def _with_refunds(
    session: Session, accounts: dict[str, Account], found: list[Transaction]
) -> tuple[Transaction, ...]:
    """Fill in what each transaction refunds, and how much of it has come back."""
    from dataclasses import replace

    from sqlalchemy import or_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    ids = [each.id for each in found]
    payment, back = aliased(_TxnRow), aliased(_TxnRow)
    query = (
        select(payment, back)
        .select_from(_RefundRow)
        .join(payment, payment.id == _RefundRow.payment_id)
        .join(back, back.id == _RefundRow.refund_id)
        .where(
            or_(payment.id.in_(ids), back.id.in_(ids)),
            payment.deleted_at.is_(None),
            back.deleted_at.is_(None),
        )
    )
    of: dict[str, Any] = {}
    returned: dict[str, int] = {}
    for paid, got in session.execute(query):
        returned[paid.id] = returned.get(paid.id, 0) + got.amount_minor
        if paid.account_id in accounts:
            of[got.id] = paid
    for index, each in enumerate(found):
        source = of.get(each.id)
        if source is not None:
            found[index] = replace(
                each,
                refund_of_id=source.id,
                refund_of_name=source.merchant or source.description or "",
                refund_of_date=source.date,
            )
        elif each.id in returned:
            found[index] = replace(each, refunded_minor=returned[each.id])
    return tuple(found)
