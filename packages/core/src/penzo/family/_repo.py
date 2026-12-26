from __future__ import annotations

from typing import TYPE_CHECKING

from ._access import _FamilyAccess
from ._manage import _FamilyManagement

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy.orm import Session, sessionmaker

    from ._model import Family, NewFamily
    from ._table import _FamilyRow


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

    def create(self, name: str, password: str) -> NewFamily:
        """Create a new family with its own encrypted database.

        Args:
            name: The family name.
            password: The family password.

        Returns:
            The new family and its recovery key. Show the key once; it cannot be read again.

        Raises:
            DuplicateFamilyError: If a family with this name already exists.
            FamilyLimitError: If the current plan does not allow another family.
            FamilyError: If the name or password is not allowed.
        """
        import os

        from penzo.data import new_id, utc_now

        from ._model import NewFamily
        from ._seal import _seal_password, _seal_recovery
        from ._table import _FamilyRow
        from ._validate import _check_password, _clean_name, _name_key

        clean = _clean_name(name)
        _check_password(password)

        row = _FamilyRow(id=new_id(), name=clean, name_key=_name_key(clean), created_at=utc_now())
        data_key = bytearray(os.urandom(32))
        try:
            _seal_password(row, data_key, password)
            recovery_key = _seal_recovery(row, data_key)
            family = self._store(row, data_key)
        finally:
            data_key[:] = bytes(len(data_key))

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

        from penzo.data import parse_id

        from ._table import _FamilyRow

        parsed = parse_id(family_id)
        with self._sessions() as session:
            row = session.scalar(
                select(_FamilyRow).where(_FamilyRow.id == parsed, _FamilyRow.deleted_at.is_(None))
            )
            return None if row is None else self._to_family(row)

    def _lock_all(self) -> None:
        """Lock every session opened through this object."""
        for session in list(self._open):
            session.lock()

    def _store(self, row: _FamilyRow, data_key: bytearray) -> Family:
        """Save the index row and create the family database, or neither."""
        from sqlalchemy.exc import IntegrityError

        from penzo._db._vault import _open_vault

        from ._errors import DuplicateFamilyError
        from ._policy import _enforce_limit

        limit = self._limit()
        path = self._vault_path(row.id)
        try:
            with self._sessions.begin() as session:
                session.add(row)
                session.flush()
                row.is_primary = _enforce_limit(session, limit) == 1
                _open_vault(path, data_key, create=True).dispose()
                return self._to_family(row)
        except IntegrityError:
            raise DuplicateFamilyError("A family with this name already exists.") from None
        except BaseException:
            path.unlink(missing_ok=True)
            raise


__all__ = ["Families"]
