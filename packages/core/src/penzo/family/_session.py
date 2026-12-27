"""A logged in family."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._session_secrets import _SessionSecrets

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine
    from sqlalchemy.orm import Session, sessionmaker

    from penzo.accounts import Accounts
    from penzo.institutions import Institutions
    from penzo.notifications._repo import Notifications
    from penzo.profiles import Profiles, TaxRegion

    from ._model import Family
    from ._repo import Families

__all__ = ["FamilySession"]


class FamilySession(_SessionSecrets):
    """A family logged in to by one of its profiles.

    The data key is held until logout. Get one from ``Families.login``; use it with ``with``.
    """

    def __init__(
        self, families: Families, family: Family, engine: Engine, data_key: bytearray
    ) -> None:
        """Hold the open database and key of a logged in family."""
        self._families = families
        self._family = family
        self._engine = engine
        self._data_key = data_key
        self._profile_id = ""
        self._is_admin = False
        self._must_change = False

    @property
    def family(self) -> Family:
        """The logged in family."""
        return self._family

    @property
    def profile_id(self) -> str:
        """The signed-in profile."""
        return self._profile_id

    @property
    def is_admin(self) -> bool:
        """Whether the signed-in profile is the family's admin."""
        return self._is_admin

    @property
    def must_change_password(self) -> bool:
        """Whether a temporary password has to be replaced first."""
        return self._must_change

    @property
    def logged_out(self) -> bool:
        """Whether the session has been logged out."""
        return not self._data_key

    @property
    def read_only(self) -> bool:
        """Whether the current plan makes this family read-only."""
        self._check_logged_in()
        return self._families.is_read_only(self._family.id)

    @property
    def profiles(self) -> Profiles:
        """The family's profiles."""
        from penzo.profiles._repo import Profiles

        self._check_ready()
        return Profiles(self)

    @property
    def accounts(self) -> Accounts:
        """The signed-in profile's accounts."""
        from penzo.accounts._repo import Accounts

        self._check_ready()
        return Accounts(self)

    @property
    def institutions(self) -> Institutions:
        """The shipped institutions and the family's own."""
        from penzo.institutions._repo import Institutions

        self._check_ready()
        return Institutions(self)

    @property
    def notifications(self) -> Notifications:
        """The signed-in profile's notifications."""
        from penzo.notifications._kind_enum import NotificationKind
        from penzo.notifications._repo import Notifications

        sources = {NotificationKind.APPROVAL: self.institutions._approval_entries}
        return Notifications(self, sources)

    @property
    def tax_region(self) -> TaxRegion:
        """The family's main tax region, the default for new profiles."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow
        from penzo.profiles._model import TaxRegion

        with self._sessions()() as session:
            row = session.get(_MetaRow, "tax_region")
            return TaxRegion.UK if row is None else TaxRegion(row.value)

    def set_tax_region(self, tax_region: TaxRegion | str) -> None:
        """Set the family's main tax region. Admin only."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow
        from penzo.profiles._model import TaxRegion
        from penzo.profiles._validate import _check_choice

        from ._errors import ReadOnlyFamilyError

        self.require_admin()
        value = _check_choice(tax_region, TaxRegion, "Tax region")
        if self.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._sessions().begin() as session:
            session.merge(_MetaRow(key="tax_region", value=value))

    def require_admin(self) -> None:
        """Check that the signed-in profile is the admin.

        Raises:
            NotAllowedError: If it is not.
            PasswordChangeRequiredError: If a temporary password is still in use.
            FamilyLoggedOutError: If the session is logged out.
        """
        from ._errors import NotAllowedError

        self._check_ready()
        if not self._is_admin:
            raise NotAllowedError("Only the family admin can do this.")

    def logout(self) -> None:
        """Wipe the data key and close the database. Logging out twice is harmless."""
        self._data_key[:] = bytes(len(self._data_key))
        del self._data_key[:]
        self._engine.dispose()

    def __enter__(self) -> FamilySession:
        """Enter a context manager."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Log out of the session."""
        self.logout()

    def _enter(self, profile_id: str | None, must_change: bool) -> None:
        """Record who signed in. The encrypted database says who the admin is."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow
        from penzo.data import parse_id

        from ._setup import _ADMIN_KEY

        with self._sessions()() as session:
            row = session.get(_MetaRow, _ADMIN_KEY)
        admin_id = "" if row is None else row.value
        self._profile_id = admin_id if profile_id is None else parse_id(profile_id)
        self._is_admin = profile_id is None or self._profile_id == admin_id
        self._must_change = must_change and not self._is_admin
        self._publish()

    def _publish(self) -> None:
        """Bring the sign-in list up to date with the profiles."""
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow
        from penzo.profiles._table import _ProfileRow

        from ._setup import _ADMIN_KEY
        from ._sign_ins import _publish

        with self._sessions()() as session:
            admin = session.get(_MetaRow, _ADMIN_KEY)
            rows = session.scalars(select(_ProfileRow)).all()
        with self._families._sessions.begin() as index:
            _publish(index, self._family.id, rows, None if admin is None else admin.value)

    def _sessions(self) -> sessionmaker[Session]:
        """Return a session factory for the family's encrypted database."""
        from sqlalchemy.orm import sessionmaker

        self._check_logged_in()
        return sessionmaker(self._engine, expire_on_commit=False)

    def _check_logged_in(self) -> None:
        """Raise when the session has been logged out."""
        from ._errors import FamilyLoggedOutError

        if self.logged_out:
            raise FamilyLoggedOutError("The family is logged out.")

    def _check_ready(self) -> None:
        """Raise when logged out, or while a temporary password is in use."""
        from ._errors import PasswordChangeRequiredError

        self._check_logged_in()
        if self._must_change:
            raise PasswordChangeRequiredError("Choose your own password first.")
