"""Deleting accounts, and dealing with them when their owner's profile is removed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

__all__: list[str] = []


def _ids_of(session: Session, profile_id: str) -> list[str]:
    """Return a profile's accounts that have not been deleted, open or closed."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    query = select(_AccountRow.id).where(
        _AccountRow.profile_id == profile_id, _AccountRow.deleted_at.is_(None)
    )
    return list(session.scalars(query))


def _count(session: Session, profile_id: str) -> int:
    return len(_ids_of(session, profile_id))


def _delete(session: Session, account_ids: list[str]) -> None:
    """Soft delete accounts and everything imported into them, with one timestamp."""
    from sqlalchemy import delete, update

    from penzo._db._vault_migrations._tables._ledger_tables import (
        _AccountRow,
        _ImportBatchRow,
        _StatementRow,
        _TxnRow,
    )
    from penzo._db._vault_migrations._tables._passwords import _PasswordRow
    from penzo.data._helpers import utc_now

    from .._validation._identifiers import _identifiers

    now = utc_now()
    # A password has no history worth keeping, so it goes for good.
    session.execute(delete(_PasswordRow).where(_PasswordRow.account_id.in_(account_ids)))
    _forget_links(session, account_ids)
    for table in (_TxnRow, _StatementRow, _ImportBatchRow):
        session.execute(
            update(table)
            .where(table.account_id.in_(account_ids), table.deleted_at.is_(None))
            .values(deleted_at=now)
        )
    session.execute(
        update(_AccountRow)
        .where(_AccountRow.id.in_(account_ids))
        .values(deleted_at=now, **dict.fromkeys(_identifiers()))
    )


def _forget_links(session: Session, account_ids: list[str]) -> None:
    """Drop the refund links and dismissed pairs that name these accounts' transactions."""
    from sqlalchemy import delete, or_, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow
    from penzo._db._vault_migrations._tables._link_tables import _DismissedRow, _RefundRow

    gone = select(_TxnRow.id).where(_TxnRow.account_id.in_(account_ids))
    for table, one, two in (
        (_RefundRow, _RefundRow.refund_id, _RefundRow.payment_id),
        (_DismissedRow, _DismissedRow.out_id, _DismissedRow.in_id),
    ):
        session.execute(delete(table).where(or_(one.in_(gone), two.in_(gone))))


def _settle(session: Session, profile_id: str, transfer_to: str | None, delete: bool) -> None:
    """Transfer or delete a removed profile's accounts.

    A transfer always succeeds. The accounts join the back of the new owner's queue, so any
    beyond the plan limit are the ones that become read-only.

    Raises:
        ProfileError: If the profile has accounts and no choice, or a bad one, was made.
    """
    from sqlalchemy import update

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.data._helpers import parse_id, utc_now
    from penzo.profiles import ProfileError, ProfileHasAccountsError

    if transfer_to is not None and delete:
        raise ProfileError("Either transfer the accounts or delete them, not both.")
    account_ids = _ids_of(session, profile_id)
    if not account_ids:
        return
    if delete:
        _delete(session, account_ids)
        return
    if transfer_to is None:
        raise ProfileHasAccountsError(
            "This profile has accounts. Choose to transfer them or delete them."
        )
    target = session.get(_ProfileRow, parse_id(transfer_to))
    if target is None or target.id == profile_id or target.deleted_at or target.archived_at:
        raise ProfileError("Accounts can only be transferred to another active profile.")
    session.execute(
        update(_AccountRow)
        .where(_AccountRow.id.in_(account_ids))
        .values(profile_id=target.id, held_since=utc_now())
    )
