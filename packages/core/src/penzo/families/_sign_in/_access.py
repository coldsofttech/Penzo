"""Opening a family: login, recovery and recovery key checks."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path
    from weakref import WeakSet

    from sqlalchemy import ColumnElement
    from sqlalchemy.orm import Session, sessionmaker

    from penzo._db._migrations._tables._family_tables import _FamilyRow

    from .._model import Family
    from .._repo import Families
    from .._session import FamilySession

__all__: list[str] = []

_WRONG_PASSWORD = "Wrong family name or password."  # noqa: S105 - a message, not a password
_WRONG_RECOVERY = "Wrong family name or recovery key."


class _FamilyAccess:
    """Mixin that opens families with their password or recovery key."""

    _sessions: sessionmaker[Session]
    _folder: Path
    _open: WeakSet[FamilySession]
    _to_family: Callable[[_FamilyRow], Family]

    def login(self, name: str, password: str, profile_id: str | None = None) -> FamilySession:
        """Sign in to a family as one of its profiles.

        Args:
            name: The family name.
            password: The profile's password. The admin's is the family password.
            profile_id: The profile to sign in as. Leave out to sign in as the admin.

        Returns:
            A logged in session. Log out, or close the client, when done.

        Raises:
            InvalidCredentialsError: If the name or password is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
        """
        import logging
        from typing import cast

        from penzo._db._vault import _open_vault

        from .._errors import InvalidCredentialsError
        from .._session import FamilySession
        from ._entries import _sign_in
        from ._seal import _spend_derivation_time

        opened = None
        where = self._by_name(name)
        if where is not None and isinstance(password, str):
            opened = _sign_in(self._sessions, where, password, profile_id)
        if opened is None:
            if where is None or not self._exists(where):
                _spend_derivation_time(password)
            logging.getLogger(__name__).warning("Sign-in refused")
            raise InvalidCredentialsError(_WRONG_PASSWORD)

        row, data_key, must_change = opened
        engine = _open_vault(self._vault_path(row.id), data_key)
        session = FamilySession(cast("Families", self), self._to_family(row), engine, data_key)
        session._enter(profile_id, must_change)
        self._open.add(session)
        logging.getLogger(__name__).info("Signed in to family %s", row.id)
        return session

    def recover(self, name: str, recovery_key: str, new_password: str) -> Family:
        """Set a new password using the recovery key. Data is not re-encrypted.

        Args:
            name: The family name.
            recovery_key: The key shown when the family was created.
            new_password: The new password.

        Returns:
            The recovered family.

        Raises:
            InvalidCredentialsError: If the name or recovery key is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
            FamilyError: If the new password is not allowed.
        """
        from .._errors import InvalidCredentialsError
        from .._validate import _check_password
        from ._seal import _seal_password

        _check_password(new_password)
        opened = self._open_recovery(name, recovery_key)
        if opened is None:
            raise InvalidCredentialsError(_WRONG_RECOVERY)

        row, data_key = opened
        with self._sessions.begin() as session:
            stored = session.merge(row, load=False)
            _seal_password(stored, data_key, new_password)
        data_key[:] = bytes(len(data_key))
        return self._to_family(row)

    def check_recovery_key(self, name: str, recovery_key: str) -> bool:
        """Check a recovery key without changing anything.

        Args:
            name: The family name.
            recovery_key: The key to check.

        Returns:
            True if the key opens the family.

        Raises:
            TooManyAttemptsError: If too many wrong attempts were made.
        """
        opened = self._open_recovery(name, recovery_key)
        if opened is None:
            return False
        opened[1][:] = bytes(len(opened[1]))
        return True

    def _open_recovery(self, name: str, recovery_key: str) -> tuple[_FamilyRow, bytearray] | None:
        """Return the row and data key opened by a recovery key, or None."""
        from ._seal import _open_with_recovery
        from ._throttle import _open_family

        where = self._by_name(name)
        if where is None:
            return None
        return _open_family(
            self._sessions, lambda row: _open_with_recovery(row, recovery_key), where
        )

    def _by_name(self, name: str) -> ColumnElement[bool] | None:
        """Return the condition matching a family name, or None for an invalid name."""
        from penzo._db._migrations._tables._family_tables import _FamilyRow

        from .._errors import FamilyError
        from .._validate import _clean_name, _name_key

        try:
            clean = _clean_name(name)
        except FamilyError:
            return None
        return _FamilyRow.name_key == _name_key(clean)

    def _exists(self, where: ColumnElement[bool]) -> bool:
        """Return whether an active family matches."""
        from sqlalchemy import select

        from penzo._db._migrations._tables._family_tables import _FamilyRow

        with self._sessions() as session:
            found = session.scalar(
                select(_FamilyRow.id).where(where, _FamilyRow.deleted_at.is_(None))
            )
        return found is not None

    def _vault_path(self, family_id: str) -> Path:
        """Return the path of a family's encrypted database."""
        return self._folder / "families" / f"{family_id}.db"
