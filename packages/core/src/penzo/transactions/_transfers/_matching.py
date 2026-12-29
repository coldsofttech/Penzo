"""Suggested transfers: listing, confirming and dismissing them. Pro."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._base import _TransactionStore

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from ._link_model import TransferSuggestion

__all__: list[str] = []

_DEFAULT_DAYS = 3
_MOST_DAYS = 14
# The meta table's key holds 40 characters, so the prefix is short.
_DAYS_KEY = "td:"


class _TransactionMatching(_TransactionStore):
    """Mixin for suggested transfers."""

    def can_suggest_transfers(self) -> bool:
        """Say whether the plan suggests transfers."""
        return self._family._families._transfer_suggestions()

    def transfer_days(self) -> int:
        """Return how many days apart the two sides of a suggestion can be."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        with self._family._sessions()() as session:
            row = session.get(_MetaRow, _DAYS_KEY + self._family.profile_id)
            return _DEFAULT_DAYS if row is None else int(row.value)

    def set_transfer_days(self, days: int) -> None:
        """Set how many days apart the two sides can be, from 0 to 14. Pro."""
        from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

        from .._errors import TransactionError

        self._require_suggestions()
        if not 0 <= days <= _MOST_DAYS:
            raise TransactionError(f"Choose from 0 to {_MOST_DAYS} days.")
        key = _DAYS_KEY + self._family.profile_id
        with self._family.accounts._write() as session:
            session.merge(_MetaRow(key=key, value=str(days)))

    def transfer_suggestions(self) -> tuple[TransferSuggestion, ...]:
        """Return pairs that look like transfers, newest first. None without Pro."""
        from ._suggest import _suggestions

        if not self.can_suggest_transfers():
            return ()
        days = self.transfer_days()
        with self._family._sessions()() as session:
            return _suggestions(self._family, session, days)

    def confirm_transfer(self, out_id: str, in_id: str) -> None:
        """Link a suggested pair as one transfer. Both entries are kept as they are. Pro.

        Raises:
            TransactionLimitError: If the plan does not include it.
            TransactionNotFoundError: If the pair is not a current suggestion.
        """
        from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
        from penzo._db._vault_migrations._tables._link_tables import _PairedRow
        from penzo.data import new_id

        from ._transfer_categories import _card_category, _family_category, _own_accounts_category

        days = self.transfer_days()
        with self._family.accounts._write() as session:
            wanted = self._suggested(session, out_id, in_id, days)
            paid, line = self._found(session, wanted.out_id)
            got = session.get_one(_TxnRow, wanted.in_id)
            other = session.query(_TxnLineRow).filter(_TxnLineRow.txn_id == got.id).one()
            if wanted.to_family:
                category = _family_category()
            else:
                category = _card_category() if wanted.card_payment else _own_accounts_category()
            link = new_id()
            for row, each in ((paid, line), (got, other)):
                row.transfer_id = link
                row.merchant = None
                each.category_id = category
            got.transfer_received = wanted.to_family
            session.add(_PairedRow(transfer_id=link))

    def dismiss_transfer(self, out_id: str, in_id: str) -> None:
        """Never suggest this pair again. Pro."""
        from penzo._db._vault_migrations._tables._link_tables import _DismissedRow

        days = self.transfer_days()
        with self._family.accounts._write() as session:
            wanted = self._suggested(session, out_id, in_id, days)
            session.merge(_DismissedRow(out_id=wanted.out_id, in_id=wanted.in_id))

    def _require_suggestions(self) -> None:
        from .._errors import TransactionLimitError

        if not self.can_suggest_transfers():
            raise TransactionLimitError("Suggested transfers need Pro.")

    def _suggested(self, session: Session, out_id: str, in_id: str, days: int) -> Any:
        """Return the pair if it is still suggested, so only those can be acted on."""
        from .._errors import TransactionNotFoundError
        from ._suggest import _suggestions

        self._require_suggestions()
        for each in _suggestions(self._family, session, days):
            if (each.out_id, each.in_id) == (out_id, in_id):
                return each
        raise TransactionNotFoundError("That suggestion is no longer available.")
