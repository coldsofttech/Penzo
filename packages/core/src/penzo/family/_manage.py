from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from builtins import list as list_type

    from sqlalchemy.orm import Session, sessionmaker

    from penzo.addons._contract import Addon

    from ._model import Family, SignInProfile
    from ._table import _FamilyRow


__all__: list[str] = []


class _FamilyManagement:
    """Mixin for family management operations."""

    _sessions: sessionmaker[Session]
    _host: object | None
    _addons: list_type[Addon] | None

    def _limit(self) -> int | None:
        """Return the plan's family limit."""
        from penzo.addons._limits import _family_limit

        return _family_limit(self._host, self._loaded_addons())

    def can_create(self) -> bool:
        """Return whether the plan allows another family."""
        from ._policy import _active_count

        limit = self._limit()
        if limit is None:
            return True
        with self._sessions() as session:
            return _active_count(session) < limit

    def _profile_limit(self, profile_type: str) -> int | None:
        """Return the plan's limit on profiles of a type in one family."""
        from penzo.addons._limits import _profile_limit

        return _profile_limit(profile_type, self._loaded_addons())

    def _account_limit(self, group: str, profile_type: str) -> int | None:
        """Return the plan's limit on a profile's accounts of a group."""
        from penzo.addons._limits import _account_limit

        return _account_limit(group, profile_type, self._loaded_addons())

    def _loaded_addons(self) -> list_type[Addon]:
        """Return the add-ons, loading them on first use."""
        from penzo.addons._discover import _load_addons

        if self._addons is None:
            self._addons = _load_addons(self._host)
        return self._addons

    @staticmethod
    def _to_family(row: _FamilyRow) -> Family:
        """Convert a database row to a family model."""
        from ._model import Family

        return Family(
            id=row.id,
            name=row.name,
            created_at=row.created_at,
            deleted_at=row.deleted_at,
            is_primary=row.is_primary,
        )

    def list(self) -> list_type[Family]:
        """List all active families ordered by creation date.

        Returns:
            A list of active family entities ordered by creation date.
        """
        from sqlalchemy import select

        from ._table import _FamilyRow

        with self._sessions() as session:
            rows = session.scalars(
                select(_FamilyRow)
                .where(_FamilyRow.deleted_at.is_(None))
                .order_by(_FamilyRow.created_at.asc())
            )

            return [self._to_family(row) for row in rows]

    def sign_ins(self, family_id: str) -> list_type[SignInProfile]:
        """Return the profiles that can be chosen at sign-in, the admin first.

        Raises:
            DataError: If the ID is not a valid UUID.
        """
        from sqlalchemy import select

        from penzo.data import parse_id

        from ._model import SignInProfile
        from ._sign_in._table import _SignInRow

        query = (
            select(_SignInRow)
            .where(_SignInRow.family_id == parse_id(family_id), _SignInRow.archived.is_(False))
            .order_by(_SignInRow.is_admin.desc(), _SignInRow.created_at, _SignInRow.id)
        )
        with self._sessions() as session:
            return [
                SignInProfile(row.id, row.name, row.avatar, row.is_admin)
                for row in session.scalars(query)
            ]

    def set_primary(self, family_id: str) -> None:
        """Set the given family as primary.

        Args:
            family_id: The ID of the family to set as primary.

        Raises:
            FamilyError: If the family does not exist.
            DataError: If the ID is not a valid UUID.
        """
        from sqlalchemy import select

        from penzo.data import parse_id

        from ._errors import FamilyError
        from ._table import _FamilyRow

        parsed = parse_id(family_id)

        with self._sessions.begin() as session:
            row = session.scalar(
                select(_FamilyRow).where(_FamilyRow.id == parsed, _FamilyRow.deleted_at.is_(None))
            )

            if row is None:
                raise FamilyError("Family not found.")

            for other in session.scalars(
                select(_FamilyRow).where(_FamilyRow.deleted_at.is_(None), _FamilyRow.id != parsed)
            ):
                other.is_primary = False
            row.is_primary = True

    def is_read_only(self, family_id: str) -> bool:
        """Check if a family is read-only based on the current plan limit.

        Args:
            family_id: The ID of the family to check.

        Returns:
            True if the family is read-only, False otherwise.

        Raises:
            FamilyError: If the family does not exist.
            DataError: If the ID is not a valid UUID.
        """
        from sqlalchemy import select

        from penzo.data import parse_id

        from ._errors import FamilyError
        from ._policy import _writable_ids
        from ._table import _FamilyRow

        parsed = parse_id(family_id)
        limit = self._limit()

        with self._sessions() as session:
            row = session.scalar(
                select(_FamilyRow.id).where(
                    _FamilyRow.id == parsed, _FamilyRow.deleted_at.is_(None)
                )
            )

            if row is None:
                raise FamilyError("Family not found.")

            return parsed not in _writable_ids(session, limit)
