"""Listing the statements imported into an account."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.importers import StatementError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _import(session: FamilySession, account: Account, name: str, month: str) -> None:
    data = f"Date,Description,Amount\n02/{month}/2026,Cafe,-3.00\n".encode()
    session.importers.commit(session.importers.read(account.id, data, file_name=name))


def test_lists_the_latest_period_first(session: FamilySession, account: Account) -> None:
    _import(session, account, "jan.csv", "01")
    _import(session, account, "mar.csv", "03")

    found = session.statements.list(account.id)

    assert [(each.file_name, each.transactions, each.has_file) for each in found] == [
        ("mar.csv", 1, True),
        ("jan.csv", 1, True),
    ]
    session.transactions.delete(found[0].transaction_id)
    assert [each.file_name for each in session.statements.list(account.id)] == ["jan.csv"]


def test_refuses_an_account_that_cannot_be_seen(session: FamilySession, account: Account) -> None:
    with pytest.raises(StatementError):
        session.statements.list("00000000-0000-0000-0000-000000000000")
