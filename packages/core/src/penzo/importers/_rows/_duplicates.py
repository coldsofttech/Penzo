"""Finding rows the account already has, as when two statements overlap."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from sqlalchemy.orm import Session

    from .._model import ImportRow

    _Saved = tuple[str | None, date, int, str | None]

__all__: list[str] = []


def _key(day: date, amount: int, description: str | None) -> tuple[date, int, str]:
    return day, amount, " ".join((description or "").casefold().split())


def _exact(rows: list[_Saved]) -> set[tuple[str, date, int]]:
    # The date and amount too, so a column that is not really an ID blocks nothing else.
    return {(external_id, day, amount) for external_id, day, amount, _ in rows if external_id}


def _is_exact(row: ImportRow, exact: set[tuple[str, date, int]]) -> bool:
    return (row.external_id or "").strip()[:100] in {
        external_id
        for external_id, day, amount in exact
        if (day, amount) == (row.date, row.amount_minor)
    }


def _saved(session: Session, account_id: str, rows: list[ImportRow], currency: str) -> list[_Saved]:
    """The account's transactions that any of the rows could repeat."""
    from sqlalchemy import func, or_, select

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    days = [row.date for row in rows if row.date is not None]
    if not days:
        return []
    ids = [row.external_id.strip()[:100] for row in rows if row.external_id]
    # The bank's wording: an overridden description must still match the statement's.
    wording = func.coalesce(_TxnRow.original_description, _TxnRow.description)
    query = select(_TxnRow.external_id, _TxnRow.date, _TxnRow.amount_minor, wording)
    query = query.where(
        _TxnRow.account_id == account_id,
        _TxnRow.currency == currency,
        _TxnRow.deleted_at.is_(None),
        _TxnRow.fee_of_id.is_(None),
        or_(_TxnRow.date.between(min(days), max(days)), _TxnRow.external_id.in_(ids)),
    )
    return [(named, day, amount, text) for named, day, amount, text in session.execute(query)]


def _refuse_repeats(
    session: Session, account_id: str, rows: list[ImportRow], currency: str
) -> None:
    """Raise if a row is certainly saved already. The reviewed rows' own flags are not trusted."""
    from .._errors import StatementError

    exact = _exact(_saved(session, account_id, rows, currency))
    if any(_is_exact(row, exact) for row in rows):
        raise StatementError(
            "Some rows are already saved with the same bank transaction ID. Leave them out."
        )


def _mark(
    session: Session, account_id: str, rows: list[ImportRow], currency: str
) -> list[ImportRow]:
    """Mark and leave out rows the account has. Two of the same need two already saved.

    A row with the bank's transaction ID is matched by it. Saved transactions without one are
    matched by date, amount and description, as are rows without one.
    """
    from collections import Counter
    from dataclasses import replace

    found = _saved(session, account_id, rows, currency)
    if not found:
        return rows
    exact = _exact(found)
    known = Counter(external_id for external_id, *_ in found if external_id)
    # By details: every saved transaction, and only those the bank gave no ID.
    saved = Counter(_key(day, amount, text) for _, day, amount, text in found)
    unnamed = Counter(_key(day, amount, text) for named, day, amount, text in found if not named)
    marked = []
    for row in rows:
        if row.date is not None and row.amount_minor is not None:
            key = _key(row.date, row.amount_minor, row.description)
            seen = False
            if row.external_id and known[row.external_id] > 0:
                known[row.external_id] -= 1
                seen = True
            else:
                details = unnamed if row.external_id else saved
                if details[key] > 0:
                    details[key] -= 1
                    seen = True
            blocked = _is_exact(row, exact)
            if seen or blocked:
                row = replace(row, duplicate=True, include=False, blocked=blocked)
        marked.append(row)
    return marked
