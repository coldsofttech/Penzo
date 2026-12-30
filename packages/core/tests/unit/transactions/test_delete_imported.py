"""Deleting one imported row."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionNotFoundError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

_CSV = b"Date,Description,Amount\n02/01/2026,Tesco Stores,-12.50\n03/01/2026,Cafe,-3.00\n"


def _import(session: FamilySession, account: Account) -> int:
    staged = session.importers.read(account.id, _CSV, file_name="a.csv")
    return session.importers.commit(staged).saved


def _amounts(session: FamilySession) -> list[int]:
    return sorted(each.amount_minor for each in session.transactions.list().items)


def test_removes_only_that_row_and_importing_again_brings_it_back(
    session: FamilySession, account: Account
) -> None:
    _import(session, account)
    gone = next(row for row in session.transactions.list().items if row.amount_minor == -1250)

    session.transactions.delete(gone.id)

    assert _amounts(session) == [-300]
    with pytest.raises(TransactionNotFoundError):
        session.transactions.get(gone.id)
    assert _import(session, account) == 1
    assert _amounts(session) == [-1250, -300]


def test_keeps_the_imported_other_side_of_a_transfer(
    session: FamilySession, account: Account
) -> None:
    savings = session.accounts.create("Pot", "cash", "GBP")
    _import(session, account)
    sent = next(row for row in session.transactions.list().items if row.amount_minor == -1250)
    session.transactions.update(sent.id, transfer_account_id=savings.id)

    session.transactions.delete(sent.id)

    # The entry made for the other account goes with it.
    assert _amounts(session) == [-300]
