from __future__ import annotations

from typing import TYPE_CHECKING

from ._management._manage import _FamilyManagement
from ._sign_in._access import _FamilyAccess

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from sqlalchemy.orm import Session, sessionmaker

    from penzo._db._migrations._tables._family_tables import _FamilyRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.profiles import Avatar

    from ._model import Family, NewFamily


class Families(_FamilyManagement, _FamilyAccess):
    """The families on this computer."""

    def __init__(
        self, sessions: sessionmaker[Session], folder: Path, host: object | None = None
    ) -> None:
        """Initialize the families repository.

        Args:
            sessions: Session factory of the family index.
            folder: The data folder that holds the family databases.
            host: What Penzo passes to add-ons.
        """
        from weakref import WeakSet

        self._sessions = sessions
        self._folder = folder
        self._host = host
        self._addons = None
        self._open = WeakSet()

    def create(
        self,
        name: str,
        password: str,
        admin_name: str,
        date_of_birth: date,
        *,
        avatar: Avatar | str = "star",
    ) -> NewFamily:
        """Create a new family with its own encrypted database.

        Args:
            name: The family name.
            password: The family password, which is also the admin's.
            admin_name: The name of the first profile, the family's admin.
            date_of_birth: The admin's, who must be 18 or over.
            avatar: The admin's avatar, one of the ``Avatar`` values.

        Returns:
            The new family and its recovery key. Show the key once; it cannot be read again.

        Raises:
            DuplicateFamilyError: If a family with this name already exists.
            FamilyLimitError: If the current plan does not allow another family.
            FamilyError: If the name or password is not allowed.
            ProfileError: If the admin's name, date of birth or avatar is not allowed.
        """
        import logging
        import os

        from penzo._db._migrations._tables._family_tables import _FamilyRow
        from penzo.data._helpers import new_id, utc_now
        from penzo.profiles._changes._new import _new_row
        from penzo.profiles._validate import _check_avatar_plan

        from ._model import NewFamily
        from ._sign_in._seal import _seal_password, _seal_recovery
        from ._validate import _check_password, _clean_name, _name_key

        clean = _clean_name(name)
        _check_password(password)
        admin = _new_row(
            admin_name,
            "adult",
            date_of_birth=date_of_birth,
            avatar=avatar,
            tax_region="UK",
            added_avatars=self._added_avatars(),
        )
        _check_avatar_plan(admin.avatar, self.locked_avatars())

        row = _FamilyRow(id=new_id(), name=clean, name_key=_name_key(clean), created_at=utc_now())
        data_key = bytearray(os.urandom(32))
        try:
            _seal_password(row, data_key, password)
            recovery_key = _seal_recovery(row, data_key)
            family = self._store(row, data_key, admin)
        finally:
            data_key[:] = bytes(len(data_key))

        logging.getLogger(__name__).info("Created family %s", row.id)
        return NewFamily(family, recovery_key)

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

        from penzo._db._migrations._tables._family_tables import _FamilyRow
        from penzo.data._helpers import parse_id

        parsed = parse_id(family_id)
        with self._sessions() as session:
            row = session.scalar(
                select(_FamilyRow).where(_FamilyRow.id == parsed, _FamilyRow.deleted_at.is_(None))
            )
            return None if row is None else self._to_family(row)

    def _logout_all(self) -> None:
        """Log out every session opened through this object."""
        for session in list(self._open):
            session.logout()

    def _store(self, row: _FamilyRow, data_key: bytearray, admin: _ProfileRow) -> Family:
        """Save the index row and create the family database, or neither."""
        from sqlalchemy.exc import IntegrityError

        from ._errors import DuplicateFamilyError
        from ._management._policy import _enforce_limit
        from ._management._setup import _create_vault
        from ._sign_in._entries import _publish

        limit = self._limit()
        path = self._vault_path(row.id)
        try:
            with self._sessions.begin() as session:
                session.add(row)
                session.flush()
                row.is_primary = _enforce_limit(session, limit) == 1
                _create_vault(path, data_key, admin)
                _publish(session, row.id, [admin], admin.id)
                return self._to_family(row)
        except IntegrityError:
            raise DuplicateFamilyError("A family with this name already exists.") from None
        except BaseException:
            path.unlink(missing_ok=True)
            raise


__all__ = ["Families"]
