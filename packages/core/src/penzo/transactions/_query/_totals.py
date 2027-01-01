"""What counts as money in and out, and the totals of a list."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

    from .._model import CurrencyTotals

__all__: list[str] = []


def _scoped(query: Any, account_ids: list[str], conditions: list[Any]) -> Any:
    """Join each transaction to its line, within the accounts and conditions given."""
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    return query.join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id).where(
        _TxnRow.account_id.in_(account_ids), _TxnRow.deleted_at.is_(None), *conditions
    )


def _totals(
    family: FamilySession,
    session: Session,
    account_ids: list[str],
    conditions: list[Any],
    *,
    everyone: bool = False,
) -> tuple[CurrencyTotals, ...]:
    from sqlalchemy import and_, case, func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    from .._model import CurrencyTotals

    amount = _TxnRow.amount_minor
    counted = _counted(family, everyone)
    query = select(
        _TxnRow.currency,
        func.sum(case((and_(counted, _money_in()), amount), else_=0)),
        func.sum(case((and_(counted, _money_out()), amount), else_=0)),
        func.count(),
    ).select_from(_TxnRow)
    query = _scoped(query, account_ids, conditions).group_by(_TxnRow.currency)
    rows = session.execute(query.order_by(_TxnRow.currency))
    return tuple(CurrencyTotals(*row) for row in rows)


def _money_in() -> Any:
    """Money received. A linked refund is not: it takes away from spending instead."""
    from sqlalchemy import and_, not_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    return and_(_TxnRow.amount_minor > 0, not_(_is_refund()))


def _money_out() -> Any:
    """Money spent, and the linked refunds that reduce it."""
    from sqlalchemy import or_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    return or_(_TxnRow.amount_minor < 0, _is_refund())


def _is_refund() -> Any:
    """Whether a transaction is linked to a payment that is still there."""
    from sqlalchemy import exists, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _RefundRow

    payment = aliased(_TxnRow)
    query = (
        select(_RefundRow.refund_id)
        .join(payment, payment.id == _RefundRow.payment_id)
        .where(_RefundRow.refund_id == _TxnRow.id, payment.deleted_at.is_(None))
    )
    return exists(query.correlate(_TxnRow))


def _counted(family: FamilySession, everyone: bool) -> Any:
    """Whether a transaction is money in or out, over transactions joined to their line."""
    from sqlalchemy import and_, func, or_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from .._transfers._transfer_categories import (
        _card_category,
        _fee_category,
        _own_accounts_category,
    )

    # Moving your own money is neither earning nor spending it.
    # A transfer to another profile is each person's spending and income, not the family's.
    unlinked = _TxnRow.transfer_id.is_(None)
    # A fee entry only records part of a transfer's amount.
    left_out = [_own_accounts_category(), _fee_category()]
    # Paying off a card isn't spending again, even when the card's side isn't in Penzo.
    if family._families._transfer_suggestions():
        left_out.append(_card_category())
    return and_(
        _TxnRow.fee_of_id.is_(None),
        unlinked if everyone else or_(unlinked, _to_another_profile()),
        func.coalesce(_TxnLineRow.category_id, "").not_in(left_out),
    )


def _to_another_profile() -> Any:
    """Whether a transaction's other side belongs to a different profile."""
    from sqlalchemy import exists, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow

    other = aliased(_TxnRow)
    here, there = aliased(_AccountRow), aliased(_AccountRow)
    query = (
        select(other.id)
        .join(there, there.id == other.account_id)
        .join(here, here.id == _TxnRow.account_id)
        .where(
            other.transfer_id == _TxnRow.transfer_id,
            other.id != _TxnRow.id,
            other.deleted_at.is_(None),
            here.profile_id != there.profile_id,
        )
    )
    return exists(query.correlate(_TxnRow))
