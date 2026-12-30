"""Undoing a whole import, and clearing up after the last row of one."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.importers import ImportSummary

_CSV = b"Date,Description,Amount\n02/01/2026,Tesco Stores,-12.50\n03/01/2026,Cafe,-3.00\n"


def _import(session: FamilySession, account: Account) -> ImportSummary:
    staged = session.importers.read(account.id, _CSV, file_name="a.csv")
    return session.importers.commit(staged)


def _kept(session: FamilySession) -> list[str]:
    folder = session._families._folder / "statements" / str(session.family.id)
    return [path.name for path in folder.iterdir()]


def test_says_what_an_undo_would_remove_and_removes_it(
    session: FamilySession, account: Account
) -> None:
    summary = _import(session, account)
    hand = session.transactions.add(account.id, session.transactions.list().items[0].date, -100)
    assert summary.transaction_id is not None
    session.transactions.update(summary.transaction_id, note="Mine")

    found = session.transactions.import_of(summary.transaction_id)

    assert (found.file_name, found.rows, found.edited, found.amount_minor) == ("a.csv", 2, 1, -1550)
    assert session.transactions.undo_import(summary.transaction_id) == 2
    assert [row.id for row in session.transactions.list().items] == [hand.id]
    assert _kept(session) == []
    assert _import(session, account).saved == 2


def test_the_file_goes_only_with_the_last_row(session: FamilySession, account: Account) -> None:
    _import(session, account)
    first, second = session.transactions.list().items

    session.transactions.delete(first.id)
    assert len(_kept(session)) == 1

    session.transactions.delete(second.id)
    assert _kept(session) == []


def test_only_an_imported_row_has_an_import(session: FamilySession, account: Account) -> None:
    added = session.transactions.add(account.id, account.created_at.date(), -100)

    with pytest.raises(TransactionError):
        session.transactions.undo_import(added.id)
