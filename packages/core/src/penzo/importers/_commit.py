"""Saving reviewed rows as one batch."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.orm import Session

    from ._model import ImportRow, StagedImport

__all__: list[str] = []


def _checked(rows: tuple[ImportRow, ...]) -> list[ImportRow]:
    """Return the rows to save, refusing any that are incomplete. Reviewed rows are not trusted."""
    from datetime import date, datetime

    from ._errors import StatementError
    from ._values import _LARGEST

    chosen = [row for row in rows if row.include]
    for row in chosen:
        if not isinstance(row.date, date) or isinstance(row.date, datetime):
            raise StatementError("Every row to be saved needs a date.")
        amount = row.amount_minor
        if type(amount) is not int or abs(amount) > _LARGEST:
            raise StatementError("Every row to be saved needs a valid amount.")
    if not chosen:
        raise StatementError("There are no rows to save.")
    return chosen


def _save(
    session: Session,
    staged: StagedImport,
    rows: list[ImportRow],
    currency: str,
    progress: Callable[[int, int], None] | None,
    cancelled: Callable[[], bool] | None,
) -> None:
    """Add the batch, statement and transactions. Raising rolls all of it back."""
    from penzo._db._vault_migrations._tables._ledger_tables import (
        _ImportBatchRow,
        _StatementRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo.data import new_id, utc_now

    from ._errors import ImportCancelledError

    now = utc_now()
    batch = _ImportBatchRow(id=new_id(), created_at=now, account_id=staged.account_id)
    days = [row.date for row in rows if row.date is not None]
    statement = _StatementRow(
        id=new_id(),
        created_at=now,
        account_id=staged.account_id,
        import_batch_id=batch.id,
        file_name=staged.file_name,
        file_sha256=staged.file_sha256,
        period_start=min(days),
        period_end=max(days),
    )
    # There are no relationships to order these by, so each parent is written first.
    for parent in (batch, statement):
        session.add(parent)
        session.flush()
    for done, row in enumerate(rows, start=1):
        if cancelled is not None and cancelled():
            raise ImportCancelledError("The import was cancelled. Nothing was saved.")
        txn = _TxnRow(
            id=new_id(),
            created_at=now,
            account_id=staged.account_id,
            statement_id=statement.id,
            date=row.date,
            description=" ".join((row.description or "").split())[:500] or None,
            amount_minor=row.amount_minor,
            currency=currency,
            external_id=(row.external_id or "").strip()[:100] or None,
        )
        session.add(txn)
        session.flush()
        session.add(
            _TxnLineRow(
                id=new_id(), txn_id=txn.id, amount_minor=txn.amount_minor, currency=currency
            )
        )
        if progress is not None:
            progress(done, len(rows))
