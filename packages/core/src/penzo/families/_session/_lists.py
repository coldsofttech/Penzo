"""The lists a signed-in family offers, and what waits for the admin across them."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ._secrets import _SessionSecrets

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.accounts import Accounts
    from penzo.categories import Categories
    from penzo.importers import Importers
    from penzo.institutions import Institutions
    from penzo.merchants import Merchants
    from penzo.notifications._model import _Entry
    from penzo.notifications._repo import Notifications
    from penzo.rules import CategoryRules
    from penzo.statements import Statements
    from penzo.transactions import Transactions

    from ._core import FamilySession

__all__: list[str] = []


class _SessionLists(_SessionSecrets):
    """The part of ``FamilySession`` that gives out its lists."""

    if TYPE_CHECKING:

        def _check_ready(self) -> None: ...

    def _session(self) -> FamilySession:
        return cast("FamilySession", self)

    @property
    def accounts(self) -> Accounts:
        """The signed-in profile's accounts."""
        from penzo.accounts import Accounts

        self._check_ready()
        return Accounts(self._session())

    @property
    def importers(self) -> Importers:
        """Statement import into the signed-in profile's accounts."""
        from penzo.importers import Importers

        self._check_ready()
        return Importers(self._session())

    @property
    def statements(self) -> Statements:
        """The original files of imported statements."""
        from penzo.statements import Statements

        self._check_ready()
        return Statements(self._session())

    @property
    def transactions(self) -> Transactions:
        """The transactions of the signed-in profile's accounts."""
        from penzo.transactions import Transactions

        self._check_ready()
        return Transactions(self._session())

    @property
    def institutions(self) -> Institutions:
        """The shipped institutions and the family's own."""
        from penzo.institutions import Institutions

        self._check_ready()
        return Institutions(self._session())

    @property
    def categories(self) -> Categories:
        """The categories and subcategories the profile can use."""
        from penzo.categories import Categories

        self._check_ready()
        return Categories(self._session())

    @property
    def merchants(self) -> Merchants:
        """The merchants the family added."""
        from penzo.merchants import Merchants

        self._check_ready()
        return Merchants(self._session())

    @property
    def category_rules(self) -> CategoryRules:
        """The rules that choose a category."""
        from penzo.rules import CategoryRules

        self._check_ready()
        return CategoryRules(self._session())

    @property
    def notifications(self) -> Notifications:
        """The signed-in profile's notifications."""
        from penzo.notifications._kind_enum import NotificationKind
        from penzo.notifications._repo import Notifications

        sources = {
            NotificationKind.APPROVAL: self.institutions._approval_entries,
            NotificationKind.CATEGORY_APPROVAL: self._category_entries,
            NotificationKind.RULE_APPROVAL: self._rule_entries,
            NotificationKind.MERCHANT_APPROVAL: self._merchant_entries,
        }
        return Notifications(self._session(), sources)

    def _category_entries(self, session: Session) -> list[_Entry] | None:
        """The categories waiting for the admin; None for every other profile."""
        if not self._session().is_admin:
            return None
        return self.categories._entries(session)

    def _rule_entries(self, session: Session) -> list[_Entry] | None:
        """The rules waiting for the admin; None for every other profile."""
        if not self._session().is_admin:
            return None
        return self.category_rules._entries(session)

    def _merchant_entries(self, session: Session) -> list[_Entry] | None:
        """The merchants waiting for the admin; None for every other profile."""
        if not self._session().is_admin:
            return None
        return self.merchants._entries(session)
