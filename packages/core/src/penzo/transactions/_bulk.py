"""Changing the category of many transactions at once."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ._base import _TransactionStore

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Any

    from sqlalchemy.orm import Session

__all__: list[str] = []


class _TransactionBulk(_TransactionStore):
    """Mixin for Pro's bulk change."""

    def can_change_in_bulk(self) -> bool:
        """Say whether the plan changes many transactions' category at once."""
        return self._family._families._bulk_category_change()

    def set_category(self, transaction_ids: Sequence[str], category_id: str) -> int:
        """Put many transactions in one category, all of them or none. Pro.

        Returns:
            How many were changed.

        Raises:
            TransactionLimitError: If the plan does not include it.
            TransactionError: If more than 10,000 are chosen.
            TransactionNotFoundError: If the profile has no such transaction.
            ReadOnlyAccountError: If one of the accounts is read-only.
        """
        from penzo._config import _LIMITS_FILE, _load_table
        from penzo.categories._plan import _sync_plan

        from ._errors import TransactionError, TransactionLimitError
        from ._transfers import _is_transfer

        if not self.can_change_in_bulk():
            raise TransactionLimitError("Changing many categories at once needs Pro.")
        ids = list(dict.fromkeys(transaction_ids))
        most = _load_table(_LIMITS_FILE, "most")["bulk_change"]
        if len(ids) > most:
            raise TransactionError(f"Choose at most {most} transactions.")
        locked = _sync_plan(self._family)
        with self._family.accounts._write() as session:
            chosen = self._category(session, category_id, locked)
            found = [self._found(session, each) for each in ids]
            for account_id in {row.account_id for row, _ in found}:
                self._check_writable(account_id)
            changed = [row for row, line in found if line.category_id != chosen]
            for _, line in found:
                line.category_id = chosen
            if not _is_transfer(session, chosen):
                # Both entries are kept: a bulk change never deletes one.
                self._unlink_all(session, [row for row, _ in found if not row.transfer_received])
            self._remember(session, changed, chosen)
            if changed:
                self._mark_reviewed(session)
        return len(found)

    def _unlink_all(self, session: Session, rows: list[Any]) -> None:
        from sqlalchemy import update

        from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

        linked = [row.transfer_id for row in rows if row.transfer_id]
        if linked:
            query = update(_TxnRow).where(_TxnRow.transfer_id.in_(linked))
            session.execute(query.values(transfer_id=None, transfer_received=False))
