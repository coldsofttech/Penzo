"""An unlocked family."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.engine import Engine
    from sqlalchemy.orm import Session, sessionmaker

    from penzo.profiles import Profiles, TaxRegion

    from ._model import Family
    from ._repo import Families
    from ._table import _FamilyRow

__all__ = ["FamilySession"]


class FamilySession:
    """An unlocked family. The data key is held in memory until the session is locked.

    Get one from ``Families.unlock``. Use it as a context manager to lock it on exit.
    """

    def __init__(
        self, families: Families, family: Family, engine: Engine, data_key: bytearray
    ) -> None:
        """Hold the open database and key of an unlocked family."""
        self._families = families
        self._family = family
        self._engine = engine
        self._data_key = data_key

    @property
    def family(self) -> Family:
        """The unlocked family."""
        return self._family

    @property
    def locked(self) -> bool:
        """Whether the session has been locked."""
        return not self._data_key

    @property
    def read_only(self) -> bool:
        """Whether the current plan makes this family read-only."""
        self._check_unlocked()
        return self._families.is_read_only(self._family.id)

    @property
    def profiles(self) -> Profiles:
        """The family's profiles."""
        from penzo.profiles._repo import Profiles

        self._check_unlocked()
        return Profiles(self)

    @property
    def tax_region(self) -> TaxRegion:
        """The family's main tax region, the default for new profiles."""
        from penzo._db._vault_tables import _MetaRow
        from penzo.profiles._model import TaxRegion

        with self._sessions()() as session:
            row = session.get(_MetaRow, "tax_region")
            return TaxRegion.UK if row is None else TaxRegion(row.value)

    def set_tax_region(self, tax_region: TaxRegion | str) -> None:
        """Set the family's main tax region."""
        from penzo._db._vault_tables import _MetaRow
        from penzo.profiles._model import TaxRegion
        from penzo.profiles._validate import _check_choice

        from ._errors import ReadOnlyFamilyError

        value = _check_choice(tax_region, TaxRegion, "Tax region")
        if self.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._sessions().begin() as session:
            session.merge(_MetaRow(key="tax_region", value=value))

    def lock(self) -> None:
        """Wipe the data key and close the database. Locking twice is harmless."""
        self._data_key[:] = bytes(len(self._data_key))
        del self._data_key[:]
        self._engine.dispose()

    def change_password(self, current_password: str, new_password: str) -> None:
        """Change the family password. Only the data key is wrapped again.

        Args:
            current_password: The password now in use.
            new_password: The new password.

        Raises:
            InvalidCredentialsError: If the current password is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
            FamilyError: If the new password is not allowed.
            FamilyLockedError: If the session is locked.
        """
        from ._seal import _seal_password
        from ._validate import _check_password

        _check_password(new_password)
        self._rewrap(
            current_password, lambda row: _seal_password(row, self._data_key, new_password)
        )

    def new_recovery_key(self, password: str) -> str:
        """Replace the recovery key. The old one stops working.

        Args:
            password: The family password.

        Returns:
            The new recovery key, to be shown once.

        Raises:
            InvalidCredentialsError: If the password is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
            FamilyLockedError: If the session is locked.
        """
        from ._seal import _seal_recovery

        keys: list[str] = []
        self._rewrap(password, lambda row: keys.append(_seal_recovery(row, self._data_key)))
        return keys[0]

    def __enter__(self) -> FamilySession:
        """Enter a context manager."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Lock the session."""
        self.lock()

    def _sessions(self) -> sessionmaker[Session]:
        """Return a session factory for the family's encrypted database."""
        from sqlalchemy.orm import sessionmaker

        self._check_unlocked()
        return sessionmaker(self._engine, expire_on_commit=False)

    def _check_unlocked(self) -> None:
        """Raise when the session has been locked."""
        from ._errors import FamilyLockedError

        if self.locked:
            raise FamilyLockedError("The family is locked.")

    def _rewrap(self, password: str, change: Callable[[_FamilyRow], object]) -> None:
        """Check the password, then apply ``change`` to the family's stored wraps."""
        from ._errors import InvalidCredentialsError
        from ._seal import _open_with_password
        from ._table import _FamilyRow
        from ._throttle import _open_family

        self._check_unlocked()
        sessions = self._families._sessions
        opened = None
        if isinstance(password, str):
            opened = _open_family(
                sessions,
                lambda row: _open_with_password(row, password),
                _FamilyRow.id == self._family.id,
            )
        if opened is None:
            raise InvalidCredentialsError("Wrong password.")

        row, data_key = opened
        data_key[:] = bytes(len(data_key))
        with sessions.begin() as session:
            change(session.merge(row, load=False))
