"""Choices kept with the family: the admin's for everyone, and each profile's own."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy.orm import Session, sessionmaker

    from .._home_model import TotalCurrencies
    from .._repo import Families

__all__: list[str] = []

_FAMILY_TRANSFERS = "family_transfers"
# Each currency takes four characters of the 200 a value holds.
_MOST_HIDDEN = 50


class _SessionSettings:
    """Mixin for the settings of ``FamilySession``."""

    if TYPE_CHECKING:
        _families: Families

        @property
        def profile_id(self) -> str: ...

        @property
        def is_admin(self) -> bool: ...

        @property
        def read_only(self) -> bool: ...

        def require_admin(self) -> None: ...

        def _sessions(self) -> sessionmaker[Session]: ...

    @property
    def family_transfers(self) -> bool:
        """Whether money can be transferred between profiles. Off until the admin turns it on."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        with self._sessions()() as session:
            row = session.get(_MetaRow, _FAMILY_TRANSFERS)
            return row is not None and row.value == "on"

    def set_family_transfers(self, enabled: bool) -> None:
        """Allow or stop new transfers between profiles. Admin only.

        Transfers already made stay linked.
        """
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        from .._errors import ReadOnlyFamilyError

        self.require_admin()
        if self.read_only:
            raise ReadOnlyFamilyError("This family is read-only on the current plan.")
        with self._sessions().begin() as session:
            session.merge(_MetaRow(key=_FAMILY_TRANSFERS, value="on" if enabled else "off"))

    def total_currencies(self) -> TotalCurrencies:
        """Return the currencies the accounts use, and those whose total cards are hidden.

        The admin's currencies are every profile's. Without Pro nothing is hidden.
        """
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        from .._home_model import TotalCurrencies

        if not self._families._money_breakdowns():
            return TotalCurrencies(available=False)
        query = select(_AccountRow.currency).where(_AccountRow.deleted_at.is_(None)).distinct()
        if not self.is_admin:
            query = query.where(_AccountRow.profile_id == self.profile_id)
        with self._sessions()() as session:
            used = tuple(sorted(session.scalars(query)))
            row = session.get(_MetaRow, self._hidden_key())
            hidden = tuple(row.value.split(",")) if row and row.value else ()
        return TotalCurrencies(available=True, currencies=used, hidden=hidden)

    def set_hidden_total_currencies(self, currencies: Iterable[str]) -> None:
        """Choose the currencies whose total cards the signed-in profile does not see. Pro.

        A currency not named here is shown, including one first used later.

        Raises:
            TransactionLimitError: Without Pro.
            TransactionError: If one is not a currency code, or there are too many.
        """
        import re

        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow
        from penzo.transactions._errors import TransactionError, TransactionLimitError

        if not self._families._money_breakdowns():
            raise TransactionLimitError("Choosing total cards needs Pro.")
        codes = sorted(set(currencies))
        if len(codes) > _MOST_HIDDEN or not all(re.fullmatch("[A-Z]{3}", code) for code in codes):
            raise TransactionError("Unknown currency")
        with self._sessions().begin() as session:
            session.merge(_MetaRow(key=self._hidden_key(), value=",".join(codes)))

    def _hidden_key(self) -> str:
        # Without the hyphens it fits the column.
        return f"cards:{self.profile_id.replace('-', '')}"
