"""The sign-in entries of a family's profiles, kept in the family index."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy import ColumnElement
    from sqlalchemy.orm import Session, sessionmaker

    from penzo._db._migrations._tables._family_tables import _FamilyRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

__all__: list[str] = []


def _publish(
    session: Session, family_id: str, profiles: Iterable[_ProfileRow], admin_id: str | None
) -> None:
    """Copy what sign-in shows from the profiles. An erased or removed one loses its sign-in."""
    from sqlalchemy import delete

    from penzo._db._migrations._tables._sign_in_tables import _SignInRow

    profiles = list(profiles)
    session.execute(
        delete(_SignInRow).where(
            _SignInRow.family_id == family_id, _SignInRow.id.not_in([each.id for each in profiles])
        )
    )
    for profile in profiles:
        row = session.get(_SignInRow, profile.id)
        if profile.deleted_at is not None:
            if row is not None:
                session.delete(row)
            continue
        if row is None:
            row = _SignInRow(id=profile.id, family_id=family_id, created_at=profile.created_at)
            session.add(row)
        row.name, row.avatar = profile.name, profile.avatar
        row.archived = profile.archived_at is not None
        row.is_admin = profile.id == admin_id


def _sign_in(
    sessions: sessionmaker[Session],
    where: ColumnElement[bool],
    password: str,
    profile_id: str | None,
) -> tuple[_FamilyRow, bytearray, bool] | None:
    """Open a family as one of its profiles, or as the admin when no profile is named.

    Returns:
        The family, its data key and whether the password must be changed, or None.
    """
    from sqlalchemy import select

    from penzo._db._migrations._tables._family_tables import _FamilyRow
    from penzo._db._migrations._tables._sign_in_tables import _SignInRow
    from penzo.data._helpers import parse_id

    from ._seal import _open_with_password
    from ._throttle import _open_family, _open_row

    with sessions() as session:
        family = session.scalar(select(_FamilyRow).where(where, _FamilyRow.deleted_at.is_(None)))
        member = None
        if family is not None and profile_id is not None:
            member = session.get(_SignInRow, parse_id(profile_id))
            if member is None or member.family_id != family.id or member.archived:
                return None
    if family is None:
        return None

    def _opener(row: _FamilyRow) -> bytearray | None:
        return _open_with_password(row, password)

    if member is None or member.is_admin:
        opened = _open_family(sessions, _opener, where)
        return None if opened is None else (opened[0], opened[1], False)
    found = _open_row(sessions, _opener, _SignInRow, _SignInRow.id == member.id)
    return None if found is None else (family, found[1], found[0].must_change)
