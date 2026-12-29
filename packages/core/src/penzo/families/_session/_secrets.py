"""Passwords and the recovery key of a logged in family."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

    from .._model import Family
    from .._repo import Families

__all__: list[str] = []


class _SessionSecrets:
    """Mixin of ``FamilySession``: changing what opens the data key."""

    _families: Families
    _family: Family
    _data_key: bytearray
    _profile_id: str
    _is_admin: bool
    _must_change: bool
    require_admin: Callable[[], None]
    _check_logged_in: Callable[[], None]

    def change_password(self, current_password: str, new_password: str) -> None:
        """Change the signed-in profile's password. The admin's is the family password.

        Args:
            current_password: The password now in use.
            new_password: The new password.

        Raises:
            InvalidCredentialsError: If the current password is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
            FamilyError: If the new password is not allowed.
            FamilyLoggedOutError: If the session is logged out.
        """
        from .._errors import FamilyError
        from .._sign_in._seal import _seal_password
        from .._validate import _check_password

        _check_password(new_password)
        if new_password == current_password:
            raise FamilyError("Choose a different password.")

        def _change(row: Any) -> None:
            _seal_password(row, self._data_key, new_password)
            if not self._is_admin:
                row.must_change = False

        self._rewrap(current_password, _change, own=not self._is_admin)
        self._must_change = False

    def new_recovery_key(self, password: str) -> str:
        """Replace the recovery key. The old one stops working. Admin only.

        Args:
            password: The family password.

        Returns:
            The new recovery key, to be shown once.

        Raises:
            NotAllowedError: If the signed-in profile is not the admin.
            InvalidCredentialsError: If the password is wrong.
            TooManyAttemptsError: If too many wrong attempts were made.
            FamilyLoggedOutError: If the session is logged out.
        """
        from .._sign_in._seal import _seal_recovery

        self.require_admin()
        keys: list[str] = []
        self._rewrap(password, lambda row: keys.append(_seal_recovery(row, self._data_key)))
        return keys[0]

    def _set_temporary_password(self, profile_id: str, password: str) -> None:
        """Let a member sign in with a password they have to replace."""
        from penzo._db._migrations._tables._sign_in_tables import _SignInRow

        from .._sign_in._seal import _seal_password

        self.require_admin()
        with self._families._sessions.begin() as session:
            row = session.get_one(_SignInRow, profile_id)
            _seal_password(row, self._data_key, password)
            row.must_change, row.failed_attempts, row.locked_until = True, 0, None

    def _rewrap(self, password: str, change: Callable[[Any], object], own: bool = False) -> None:
        """Check a password, then apply ``change`` to the stored wraps it opens.

        ``own`` checks the signed-in member's password, otherwise the family's.
        """
        from penzo._db._migrations._tables._family_tables import _FamilyRow
        from penzo._db._migrations._tables._sign_in_tables import _SignInRow

        from .._errors import InvalidCredentialsError
        from .._sign_in._seal import _open_with_password
        from .._sign_in._throttle import _open_family, _open_row

        self._check_logged_in()
        sessions = self._families._sessions

        def _opener(row: Any) -> bytearray | None:
            return _open_with_password(row, password)

        opened = None
        if isinstance(password, str):
            if own:
                where = _SignInRow.id == self._profile_id
                opened = _open_row(sessions, _opener, _SignInRow, where)
            else:
                opened = _open_family(sessions, _opener, _FamilyRow.id == self._family.id)
        if opened is None:
            raise InvalidCredentialsError("Wrong password.")

        row, data_key = opened
        data_key[:] = bytes(len(data_key))
        with sessions.begin() as session:
            change(session.merge(row, load=False))
