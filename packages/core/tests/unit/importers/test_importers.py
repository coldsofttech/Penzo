"""Importing a CSV statement: reading, review, duplicates and saving."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.importers import (
    ColumnMapping,
    ImportCancelledError,
    MappingRequiredError,
    StatementError,
)

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.importers import StagedImport

_CSV = (
    b"Date,Description,Money Out,Money In,Balance\n"
    b"01/02/2026,Opening balance,,,100.00\n"
    b"02/02/2026,Coffee  Shop,3.50,,96.50\n"
    b'13/02/2026,Salary,,"1,200.00",1296.50\n'
    b"oops,Broken,1.00,,\n"
)


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")


def _import(session: FamilySession, account: Account, data: bytes = _CSV) -> StagedImport:
    return session.importers.read(account.id, data, file_name="feb.csv")


def test_reads_rows_for_review(session: FamilySession, account: Account) -> None:
    rows = _import(session, account).rows

    assert [(r.date, r.description, r.amount_minor, r.include) for r in rows] == [
        (date(2026, 2, 2), "Coffee Shop", -350, True),
        (date(2026, 2, 13), "Salary", 120000, True),
        (None, "Broken", -100, False),
    ]
    assert session.accounts.contents(account.id).transactions == 0


def test_commit_saves_once_and_finds_duplicates(session: FamilySession, account: Account) -> None:
    summary = session.importers.commit(_import(session, account))

    assert (summary.rows_read, summary.needing_attention, summary.saved) == (3, 1, 2)
    assert session.accounts.contents(account.id).transactions == 2
    again = _import(session, account)
    assert [r.duplicate for r in again.rows] == [True, True, False]
    with pytest.raises(StatementError, match="no rows"):
        session.importers.commit(again)


def test_cancel_saves_nothing(session: FamilySession, account: Account) -> None:
    answers = iter([False, True])

    with pytest.raises(ImportCancelledError):
        session.importers.commit(_import(session, account), cancelled=lambda: next(answers))

    contents = session.accounts.contents(account.id)
    assert (contents.statements, contents.transactions) == (0, 0)


def test_edited_rows_are_checked(session: FamilySession, account: Account) -> None:
    staged = _import(session, account)
    rows = (*staged.rows[:2], replace(staged.rows[2], include=True))

    with pytest.raises(StatementError, match="date"):
        session.importers.commit(replace(staged, rows=rows))


def test_unknown_headings_need_a_mapping(session: FamilySession, account: Account) -> None:
    data = b"When;What;Sum\n2026-03-01;Rent;-900,50\n"

    with pytest.raises(MappingRequiredError) as raised:
        _import(session, account, data)

    assert raised.value.columns == ["When", "What", "Sum"]
    mapping = ColumnMapping(date="When", description="What", amount="Sum")
    staged = session.importers.read(account.id, data, file_name="x.csv", mapping=mapping)
    assert [r.amount_minor for r in staged.rows] == [-90050]


def test_card_spending_listed_as_positive_is_flipped(session: FamilySession) -> None:
    card = session.accounts.create("Card", "credit", "GBP", institution="Amex", country="GB")
    data = b"Date,Description,Amount\n01/03/2026,A,5.00\n02/03/2026,B,6.00\n03/03/2026,C,-11.00\n"

    staged = _import(session, card, data)

    assert staged.mapping.invert
    assert [r.amount_minor for r in staged.rows] == [-500, -600, 1100]


@pytest.mark.parametrize("data", [b"", b"\x00\x01binary", b"just one line\n"])
def test_rejects_files_without_rows(session: FamilySession, account: Account, data: bytes) -> None:
    with pytest.raises(StatementError):
        _import(session, account, data)


def test_suggests_the_only_account_named_in_the_file(session: FamilySession) -> None:
    main = session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")
    session.accounts.update(main.id, account_number="12345678")

    assert session.importers.suggest_account(b"Account,1234 5678\nDate,Amount\n") == main.id
    assert session.importers.suggest_account(b"Reference 9912345678\n") is None


def test_a_transaction_id_finds_duplicates_however_the_row_reads(
    session: FamilySession, account: Account
) -> None:
    before = b"Transaction ID,Date,Description,Amount\n"
    first = _import(session, account, before + b"tx_1,02/02/2026,Coffee,-3.50\n")
    assert first.mapping.transaction_id == "Transaction ID"
    session.importers.commit(first)

    again = before + b"tx_1,02/02/2026,Renamed,-3.50\ntx_2,02/02/2026,Coffee,-3.50\n"
    rows = _import(session, account, again).rows

    assert [row.duplicate for row in rows] == [True, False]
