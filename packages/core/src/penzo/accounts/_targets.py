"""The accounts of other profiles that money can be sent to."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.family._session import FamilySession

    from ._model import TransferTarget

__all__: list[str] = []


def _targets(family: FamilySession) -> tuple[TransferTarget, ...]:
    """Return other active profiles' open, writable accounts: names and owners only."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    from ._model import TransferTarget

    if not family.family_transfers:
        return ()
    owners = {each.id: each.name for each in family.profiles.list() if each.id != family.profile_id}
    query = select(_AccountRow).where(
        _AccountRow.profile_id.in_(list(owners)),
        _AccountRow.deleted_at.is_(None),
        _AccountRow.closed_at.is_(None),
    )
    with family._sessions()() as session:
        rows = list(session.scalars(query.order_by(_AccountRow.created_at, _AccountRow.id)))
    return tuple(
        TransferTarget(
            id=each.id,
            name=each.name,
            type=each.type,
            currency=each.currency,
            owner_name=owners[each.profile_id],
        )
        for each in family.accounts._to_accounts(rows)
        if not each.read_only
    )
