"""A profile's first steps with Penzo, ticked from what the family has recorded."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from .._session import FamilySession
    from ._home_model import GettingStarted

__all__: list[str] = []

# Keys of the family's ``meta`` table, one for each profile.
_REVIEWED = "review"
_FINISHED = "started"


def _key(name: str, profile_id: str) -> str:
    # Without the hyphens it fits the column.
    return f"{name}:{profile_id.replace('-', '')}"


def _mark(session: Session, name: str, profile_id: str) -> None:
    """Remember something a profile has done. Saying it twice is harmless."""
    from sqlalchemy.dialects.sqlite import insert

    from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

    row = insert(_MetaRow).values(key=_key(name, profile_id), value="yes")
    session.execute(row.on_conflict_do_nothing())


def _marked(session: Session, name: str, profile_id: str) -> bool:
    from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

    return session.get(_MetaRow, _key(name, profile_id)) is not None


def _mark_reviewed(session: Session, profile_id: str) -> None:
    """Remember that the profile has corrected a merchant or category itself."""
    _mark(session, _REVIEWED, profile_id)


def _has_account(session: Session, profile_id: str) -> bool:
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    query = select(_AccountRow.id).where(
        _AccountRow.profile_id == profile_id, _AccountRow.deleted_at.is_(None)
    )
    return session.scalar(query.limit(1)) is not None


def _has_transaction(session: Session, profile_id: str) -> bool:
    """Say whether the profile added or imported one; a transfer sent to it does not count."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow

    query = (
        select(_TxnRow.id)
        .join(_AccountRow, _AccountRow.id == _TxnRow.account_id)
        .where(
            _AccountRow.profile_id == profile_id,
            _AccountRow.deleted_at.is_(None),
            _TxnRow.deleted_at.is_(None),
            _TxnRow.transfer_received.is_(False),
        )
    )
    return session.scalar(query.limit(1)) is not None


def _has_profiles(session: Session) -> bool:
    """Say whether the admin has added anyone besides themselves."""
    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    query = select(func.count()).select_from(_ProfileRow).where(_ProfileRow.deleted_at.is_(None))
    return (session.scalar(query) or 0) > 1


def _getting_started(family: FamilySession) -> GettingStarted:
    """Return the signed-in profile's steps, remembering once they are all done."""
    from ._home_model import GettingStarted, StartStep

    profile = family.profile_id
    with family._sessions()() as session:
        if _marked(session, _FINISHED, profile):
            return GettingStarted(finished=True)
        steps = [StartStep("profiles", _has_profiles(session))] if family.is_admin else []
        steps += [
            StartStep("account", _has_account(session, profile)),
            StartStep("transaction", _has_transaction(session, profile)),
            StartStep("review", _marked(session, _REVIEWED, profile)),
        ]
    if not all(step.done for step in steps):
        return GettingStarted(finished=False, steps=tuple(steps))
    with family._sessions().begin() as session:
        _mark(session, _FINISHED, profile)
    return GettingStarted(finished=True)
