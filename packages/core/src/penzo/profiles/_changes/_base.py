"""Reading profiles and the rules every change shares."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.families import FamilySession

    from .._model import Profile

__all__: list[str] = []


class _ProfileStore:
    """Base of ``Profiles``: access to the family's database and its plan limits."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @contextmanager
    def _write(self) -> Generator[Session]:
        """Open a transaction for a change.

        Raises:
            ReadOnlyFamilyError: If the plan makes the family read-only.
            DuplicateProfileError: If the change repeats a profile name.
        """
        from sqlalchemy.exc import IntegrityError

        from penzo.families import ReadOnlyFamilyError

        from .._errors import DuplicateProfileError

        if self._family.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        try:
            with self._family._sessions().begin() as session:
                yield session
        except IntegrityError:
            raise DuplicateProfileError("A profile with this name already exists.") from None
        self._family._publish()

    def _check_not_admin(self, row: _ProfileRow) -> None:
        """Refuse to archive or remove the admin, who is the one signed in."""
        from .._errors import ProfileError

        if row.id == self._family.profile_id:
            raise ProfileError("The admin profile cannot be archived or removed.")

    def _limit(self, profile_type: str) -> int | None:
        """Return how many active profiles of a type the plan allows, None for no limit."""
        return self._family._families._profile_limit(profile_type)

    def _row(self, session: Session, profile_id: str) -> _ProfileRow:
        """Return a profile that has not been removed."""
        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
        from penzo.data._helpers import parse_id

        from .._errors import ProfileNotFoundError

        row = session.get(_ProfileRow, parse_id(profile_id))
        if row is None or row.deleted_at is not None:
            raise ProfileNotFoundError("Profile not found.")
        return row

    def _writable(self, session: Session, row: _ProfileRow, limit: int | None) -> bool:
        """Return whether a profile holds one of the plan's slots, longest held first."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        if limit is None or row.archived_at is not None:
            return True
        holders = session.scalars(
            select(_ProfileRow.id)
            .where(
                _ProfileRow.type == row.type,
                _ProfileRow.archived_at.is_(None),
                _ProfileRow.deleted_at.is_(None),
            )
            .order_by(_ProfileRow.type_since, _ProfileRow.id)
            .limit(limit)
        )
        return row.id in set(holders)

    def _active_of_type(self, session: Session, profile_type: str) -> int:
        """Return how many active profiles of a type the family has."""
        from sqlalchemy import func, select

        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        return session.scalars(
            select(func.count(_ProfileRow.id)).where(
                _ProfileRow.type == profile_type,
                _ProfileRow.archived_at.is_(None),
                _ProfileRow.deleted_at.is_(None),
            )
        ).one()

    def _claim_slot(self, session: Session, profile_type: str, limit: int | None) -> None:
        """Refuse a change that leaves more active profiles of a type than the plan allows."""
        from .._errors import ProfileLimitError

        session.flush()
        if limit is not None and self._active_of_type(session, profile_type) > limit:
            noun = "profile" if limit == 1 else "profiles"
            raise ProfileLimitError(f"Free allows {limit} {profile_type} {noun}; Pro allows more.")

    @staticmethod
    def _to_profile(row: _ProfileRow) -> Profile:
        """Convert a database row to a profile."""
        from .._model import Profile, ProfileType, TaxRegion

        return Profile(
            id=row.id,
            name=row.name,
            type=ProfileType(row.type),
            avatar=row.avatar,
            tax_region=TaxRegion(row.tax_region),
            created_at=row.created_at,
            date_of_birth=row.date_of_birth,
            archived_at=row.archived_at,
        )
