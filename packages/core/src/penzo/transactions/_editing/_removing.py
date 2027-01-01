"""Deleting a transaction, or everything one statement import added."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._base import _TransactionStore

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

    from .._model import Transaction
    from ._imported import ImportedStatement

__all__: list[str] = []


def _remove(family: FamilySession, session: Session, row: Any) -> None:
    """Soft delete a row, with its transfer and refund links."""
    from penzo.data._helpers import utc_now

    from .._refunds._refunds import _forget_refunds
    from .._transfers._transfers import _unlink

    _unlink(family, session, row)
    _forget_refunds(session, row.id)
    row.deleted_at = utc_now()


def _rows_of(session: Session, statement_id: str) -> list[tuple[Any, Any]]:
    """Return the transactions left from a statement, each with its line."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    query = (
        select(_TxnRow, _TxnLineRow)
        .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
        .where(_TxnRow.statement_id == statement_id, _TxnRow.deleted_at.is_(None))
    )
    return [(row, line) for row, line in session.execute(query)]


def _retire_if_empty(session: Session, statement_id: str) -> bool:
    """Soft delete a statement and its batch once no transaction is left from it."""
    from penzo._db._vault_migrations._tables._ledger_tables import _ImportBatchRow, _StatementRow
    from penzo.data._helpers import utc_now

    session.flush()
    if _rows_of(session, statement_id):
        return False
    statement = session.get_one(_StatementRow, statement_id)
    batch = session.get_one(_ImportBatchRow, statement.import_batch_id)
    statement.deleted_at = batch.deleted_at = utc_now()
    return True


class _TransactionRemoval(_TransactionStore):
    """Mixin for deleting."""

    if TYPE_CHECKING:

        def get(self, transaction_id: str) -> Transaction: ...

    def delete(self, transaction_id: str) -> None:
        """Delete a transaction. Importing its statement again brings an imported one back.

        Deleting one side of a transfer deletes the other too, or only unlinks an imported one.
        Deleting the last one left from a statement also deletes Penzo's copy of its file.

        Raises:
            LockedValueError: If another profile sent it and it was not imported.
        """
        from penzo.statements._keep import _discard_unused

        from .._errors import LockedValueError

        self._check_writable(self.get(transaction_id).account_id)
        with self._family.accounts._write() as session:
            row, _ = self._found(session, transaction_id)
            # An imported one is from this account's own statement, whoever sent the money.
            if row.transfer_received and row.statement_id is None:
                raise LockedValueError("Only the sender can delete this transfer.")
            _remove(self._family, session, row)
            retired = row.statement_id is not None and _retire_if_empty(session, row.statement_id)
        if retired:
            _discard_unused(self._family)

    def import_of(self, transaction_id: str) -> ImportedStatement:
        """Return what is left of the statement a transaction was imported from.

        Raises:
            TransactionError: If it was not imported.
        """
        from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow

        from ._imported import ImportedStatement

        with self._family._sessions()() as session:
            row = self._imported(session, transaction_id)
            statement = session.get_one(_StatementRow, row.statement_id)
            rows = _rows_of(session, statement.id)
            edited = sum(
                bool(txn.original_description is not None or line.chosen or line.note)
                for txn, line in rows
            )
            return ImportedStatement(
                file_name=statement.file_name,
                imported_at=statement.created_at,
                rows=len(rows),
                edited=edited,
                amount_minor=sum(txn.amount_minor for txn, _ in rows),
                currency=row.currency,
            )

    def undo_import(self, transaction_id: str) -> int:
        """Delete every transaction from the same statement, and Penzo's copy of its file.

        Rows from other statements are only unlinked. Importing the file again brings them back.

        Returns:
            How many transactions were deleted.

        Raises:
            TransactionError: If it was not imported.
        """
        from penzo.statements._keep import _discard_unused

        self._check_writable(self.get(transaction_id).account_id)
        with self._family.accounts._write() as session:
            statement_id = self._imported(session, transaction_id).statement_id
            rows = _rows_of(session, statement_id)
            for row, _ in rows:
                _remove(self._family, session, row)
            _retire_if_empty(session, statement_id)
        _discard_unused(self._family)
        return len(rows)

    def _imported(self, session: Session, transaction_id: str) -> Any:
        """Return one of the profile's own imported rows."""
        from .._errors import TransactionError

        row, _ = self._found(session, transaction_id)
        if row.statement_id is None:
            raise TransactionError("This transaction was not imported from a statement.")
        return row
