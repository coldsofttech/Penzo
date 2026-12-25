from __future__ import annotations

from typing import TYPE_CHECKING

from ._manage import _FamilyManagement

if TYPE_CHECKING:
    from sqlalchemy.orm import Session, sessionmaker

    from ._model import Family


class Families(_FamilyManagement):
    """SQLAlchemy 2.0 ORM repository for family entities."""

    def __init__(self, sessions: sessionmaker[Session], host: object | None = None) -> None:
        """Initialize the families repository.

        Args:
            sessions: SQLAlchemy session factory.
            host: What Penzo passes to add-ons, or None when there is no settings file.
        """
        self._sessions = sessions
        self._host = host
        self._addons = None

    def create(self, name: str, password: str) -> Family:
        """Create a new family with the given name and password.

        Args:
            name: The family name.
            password: The family password.

        Returns:
            The created family entity.

        Raises:
            DuplicateFamilyError: If a family with this name already exists.
            FamilyLimitError: If the current plan does not allow another family.
        """
        from sqlalchemy.exc import IntegrityError

        from penzo.data import new_id, utc_now

        from ._errors import DuplicateFamilyError
        from ._password import _hash_password
        from ._policy import _enforce_limit
        from ._table import _FamilyRow
        from ._validate import _check_password, _clean_name, _name_key

        clean = _clean_name(name)
        _check_password(password)

        row = _FamilyRow(
            id=new_id(),
            name=clean,
            name_key=_name_key(clean),
            password_hash=_hash_password(password),
            created_at=utc_now(),
            deleted_at=None,
        )
        limit = self._limit()

        try:
            with self._sessions.begin() as session:
                session.add(row)
                session.flush()
                row.is_primary = _enforce_limit(session, limit) == 1
                family = self._to_family(row)
        except IntegrityError:
            raise DuplicateFamilyError("A family with this name already exists.") from None

        return family

    def get(self, family_id: str) -> Family | None:
        """Retrieve a family by its ID.

        Args:
            family_id: The family ID to retrieve.

        Returns:
            The family if found, otherwise None.

        Raises:
            DataError: If the ID is not a valid UUID.
        """
        from sqlalchemy import select

        from penzo.data import parse_id

        from ._table import _FamilyRow

        parsed = parse_id(family_id)
        with self._sessions() as session:
            row = session.scalar(
                select(_FamilyRow).where(_FamilyRow.id == parsed, _FamilyRow.deleted_at.is_(None))
            )
            return None if row is None else self._to_family(row)

    def verify(self, name: str, password: str) -> bool:
        """Verify a family name and password.

        Args:
            name: The family name.
            password: The family password.

        Returns:
            True if the credentials are valid, otherwise False.
        """
        from sqlalchemy import select

        from ._errors import FamilyError
        from ._password import _verify_password
        from ._table import _FamilyRow
        from ._validate import _clean_name, _name_key

        try:
            clean = _clean_name(name)
        except FamilyError:
            return False

        if not isinstance(password, str):
            return False

        with self._sessions() as session:
            stored = session.scalar(
                select(_FamilyRow.password_hash).where(
                    _FamilyRow.name_key == _name_key(clean), _FamilyRow.deleted_at.is_(None)
                )
            )

        return stored is not None and _verify_password(password, stored)


__all__ = ["Families"]
