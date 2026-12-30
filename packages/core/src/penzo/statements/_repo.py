"""Opening the statement a transaction was imported from."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.families import FamilySession

    from ._model import StatementFile

__all__ = ["Statements"]


class Statements:
    """The original files of imported statements. Get it from ``FamilySession.statements``."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    def open(self, transaction_id: str) -> StatementFile:
        """Return the file a transaction was imported from.

        The admin can open any. Others can open one only when every account it was imported into
        is their own.

        Raises:
            StatementError: If there is no file, it cannot be read or it may not be seen.
        """
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow, _TxnRow
        from penzo.data import parse_id
        from penzo.importers import StatementError
        from penzo.importers._reading._passwords import _remembered

        from ._keep import _read_kept
        from ._model import StatementFile
        from ._view import _viewable

        listed = self._family.accounts.list(include_closed=True, everyone=self._family.is_admin)
        accounts = {each.id: each for each in listed}
        query = (
            select(_StatementRow)
            .join(_TxnRow, _TxnRow.statement_id == _StatementRow.id)
            .where(_TxnRow.id == parse_id(transaction_id), _TxnRow.deleted_at.is_(None))
        )
        with self._family._sessions()() as session:
            row = session.scalar(query)
            if row is None or row.account_id not in accounts:
                raise StatementError("There is no statement to show for this transaction.")
            if not _viewable(session, [row.id], set(accounts)):
                raise StatementError("There is no statement to show for this transaction.")
        data = _read_kept(self._family, str(row.original_ref))
        if data is None:
            raise StatementError("The statement file is missing or damaged.")
        own = accounts[row.account_id].profile_id == self._family.profile_id
        password = _remembered(self._family, row.account_id) if own else None
        return StatementFile(row.file_name, data, password)
