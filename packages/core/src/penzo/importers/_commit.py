"""Saving reviewed rows as one batch."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from sqlalchemy.orm import Session

    from penzo._engine import _Categoriser
    from penzo.families import FamilySession

    from ._model import ImportRow, ImportSummary, StagedImport
    from ._repo import Importers

__all__: list[str] = []


def _checked(rows: tuple[ImportRow, ...]) -> list[ImportRow]:
    """Return the rows to save, refusing any that are incomplete. Reviewed rows are not trusted."""
    from datetime import date, datetime

    from ._errors import StatementError
    from ._rows._values import _LARGEST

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
    family: FamilySession,
    session: Session,
    staged: StagedImport,
    rows: list[ImportRow],
    currency: str,
    categorise: _Categoriser,
    progress: Callable[[int, int], None] | None,
    cancelled: Callable[[], bool] | None,
    kept: str | None,
) -> list[str]:
    """Add the batch, statement and transactions. Raising rolls all of it back.

    Returns the ids of the transactions added.
    """
    from decimal import Decimal

    from penzo._db._vault_migrations._tables._ledger_tables import (
        _ImportBatchRow,
        _StatementRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo.data._helpers import new_id, utc_now
    from penzo.money._currency import _exponent
    from penzo.transactions._transfers._rule_link import _pair_existing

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
        original_ref=kept,
        period_start=min(days),
        period_end=max(days),
    )
    # There are no relationships to order these by, so each parent is written first.
    for parent in (batch, statement):
        session.add(parent)
        session.flush()
    scale = -_exponent(currency)
    added = []
    for done, row in enumerate(rows, start=1):
        if cancelled is not None and cancelled():
            raise ImportCancelledError("The import was cancelled. Nothing was saved.")
        description = " ".join((row.description or "").split())[:500]
        amount = Decimal(row.amount_minor or 0).scaleb(scale)
        found = categorise(description, amount, staged.account_id, when=row.date)
        txn = _TxnRow(
            id=new_id(),
            created_at=now,
            account_id=staged.account_id,
            statement_id=statement.id,
            date=row.date,
            description=description or None,
            merchant=found.merchant[:60] or None,
            amount_minor=row.amount_minor,
            currency=currency,
            external_id=(row.external_id or "").strip()[:100] or None,
        )
        session.add(txn)
        session.flush()
        added.append(txn.id)
        line = _TxnLineRow(
            id=new_id(),
            txn_id=txn.id,
            amount_minor=txn.amount_minor,
            currency=currency,
            category_id=found.category_id or None,
            reason=found.reason[:200],
            needs_review=found.review,
        )
        session.add(line)
        if found.transfer_account_id:
            _pair_existing(family, session, txn, line, found.transfer_account_id)
        if progress is not None:
            progress(done, len(rows))
    return added


def _commit(
    importers: Importers,
    staged: StagedImport,
    progress: Callable[[int, int], None] | None,
    cancelled: Callable[[], bool] | None,
) -> ImportSummary:
    """Keep the statement's file and save its reviewed rows. See ``Importers.commit``."""
    import logging

    from penzo._engine import _Categoriser, _file_recurring, _prepare
    from penzo.statements._keep import _keeping
    from penzo.transactions._currency import _chosen_currency

    from ._model import ImportSummary
    from ._rows._duplicates import _refuse_repeats

    family = importers._family
    account = importers._account(staged.account_id)
    currency = _chosen_currency(family, account, staged.currency or None)
    rows = _checked(staged.rows)
    accounts = family.accounts
    rules = family.category_rules
    _prepare(rules)
    # The file is entered first and left last, so a failed save removes it.
    with _keeping(family, staged.content, staged.file_sha256) as kept, accounts._write() as session:
        accounts._row(session, account.id)
        _refuse_repeats(session, account.id, rows, currency)
        categorise = _Categoriser(rules, session)
        added = _save(
            family, session, staged, rows, currency, categorise, progress, cancelled, kept
        )
        _file_recurring(family, session, account.id, added)
    logging.getLogger(__name__).info("Imported a statement of %d rows", len(rows))
    return ImportSummary(
        rows_read=len(staged.rows),
        needing_attention=sum(row.problem is not None for row in staged.rows),
        duplicates=sum(row.duplicate for row in staged.rows),
        saved=len(rows),
        balance_check=importers.check_balances(staged.rows, invert=staged.mapping.invert),
        transaction_id=added[0] if added else None,
    )
