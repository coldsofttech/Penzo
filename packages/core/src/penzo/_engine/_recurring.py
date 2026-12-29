"""Payments of the same name and amount, month after month, filed as subscriptions."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import date

    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _settings() -> dict[str, Any]:
    from penzo._config import _BUILTIN_RULES_FILE, _load_table

    return _load_table(_BUILTIN_RULES_FILE, "recurring")


def _monthly(days: set[date]) -> set[date]:
    """Return the days that belong to a run of at least three, a month apart."""
    settings = _settings()
    month = range(settings["min_days"], settings["max_days"] + 1)
    ordered = sorted(days)

    def _runs(sequence: list[date]) -> dict[date, int]:
        longest: dict[date, int] = {}
        for day in sequence:
            longest[day] = 1 + max(
                (n for other, n in longest.items() if abs((day - other).days) in month), default=0
            )
        return longest

    before, after = _runs(ordered), _runs(ordered[::-1])
    return {day for day in ordered if before[day] + after[day] - 1 >= settings["cycles"]}


def _file_recurring(
    family: FamilySession, session: Session, account_id: str, added: Sequence[str]
) -> None:
    """File the newly added payments that recur and that no rule placed. Earlier ones stay."""
    if not added or not family._families._detects_recurring():
        return
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow
    from penzo.transactions._query._filters import _uncategorised

    from ._learn import _name

    target = session.scalar(
        select(_CategoryRow.id).where(
            _CategoryRow.key == _settings()["category"], _CategoryRow.deleted_at.is_(None)
        )
    )
    if target is None:
        return
    new = set(added)
    query = (
        select(_TxnRow, _TxnLineRow)
        .join(_TxnLineRow, _TxnLineRow.txn_id == _TxnRow.id)
        .where(
            _TxnRow.account_id == account_id,
            _TxnRow.deleted_at.is_(None),
            _TxnRow.amount_minor < 0,
            _TxnRow.fee_of_id.is_(None),
        )
    )
    groups: dict[tuple[str, int], list[tuple[str, date, Any]]] = {}
    for row, line in session.execute(query):
        name = _name(row.merchant) or _name(row._bank_description)
        if name:
            groups.setdefault((name, row.amount_minor), []).append((row.id, row.date, line))
    unplaced = (None, _uncategorised())
    for entries in groups.values():
        if not any(each in new for each, _, _ in entries):
            continue
        days = _monthly({day for _, day, _ in entries})
        for each, day, line in entries:
            if each in new and day in days and line.category_id in unplaced:
                line.category_id = target
