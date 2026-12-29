"""Importing a digital PDF statement: reading, passwords, scans and progress."""

# ruff: noqa: S106 - made-up passwords for test files

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from penzo.importers import (
    ImportCancelledError,
    MappingRequiredError,
    PasswordRequiredError,
    StatementError,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.importers import StagedImport


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Example", country="GB")


def _read(session: FamilySession, account: Account, data: bytes, **options: Any) -> StagedImport:
    return session.importers.read(account.id, data, file_name="jan.pdf", **options)


def test_reads_and_saves_rows(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    staged = _read(session, account, make_statement())

    assert staged.file_type == "pdf"
    assert [(r.date, r.description, r.amount_minor) for r in staged.rows] == [
        (date(2025, 12, 30), "CARD PAYMENT COFFEE HIGH STREET", -350),
        (date(2025, 12, 30), "BUS FARE", -200),
        (date(2026, 1, 2), "SALARY", 120000),
    ]
    assert session.importers.commit(staged).saved == 3


def test_password_is_asked_for_and_remembered_only_when_chosen(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    locked = make_statement("secret")
    with pytest.raises(PasswordRequiredError, match="needs a password"):
        _read(session, account, locked)
    with pytest.raises(PasswordRequiredError, match="did not open"):
        _read(session, account, locked, password="wrong", remember_password=True)

    _read(session, account, locked, password="secret")
    assert not session.importers.has_password(account.id)

    _read(session, account, locked, password="secret", remember_password=True)
    assert session.importers.has_password(account.id)
    assert len(_read(session, account, locked).rows) == 3
    with pytest.raises(PasswordRequiredError, match="needs a password"):
        _read(session, account, make_statement("changed"))

    session.importers.forget_password(account.id)
    with pytest.raises(PasswordRequiredError):
        _read(session, account, locked)


def test_deleting_an_account_forgets_its_password(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    from penzo.importers._reading._passwords import _remembered

    _read(session, account, make_statement("secret"), password="secret", remember_password=True)

    session.accounts.delete(account.id)

    assert _remembered(session, account.id) is None


@pytest.mark.parametrize(
    ("data", "message"),
    [(None, "scanned image"), (b"%PDF-not really", "not a valid PDF")],
)
def test_unreadable_files(
    session: FamilySession,
    account: Account,
    data: bytes | None,
    message: str,
    make_pdf: Callable[..., bytes],
) -> None:
    with pytest.raises(StatementError, match=message):
        _read(session, account, data or make_pdf([]))


def test_unknown_layout_asks_for_the_columns(
    session: FamilySession,
    account: Account,
    make_pdf: Callable[..., bytes],
) -> None:
    lines = [
        (40, 50, "01/02/2026"),
        (120, 50, "CORNER SHOP"),
        (400, 50, "4.00"),
        (40, 62, "02/02/2026"),
        (120, 62, "THE PUB"),
        (470, 62, "9.00"),
    ]

    with pytest.raises(MappingRequiredError) as raised:
        _read(session, account, make_pdf(lines))

    assert raised.value.columns == ["Date", "Description", "Money 1", "Money 2"]


def test_reports_each_page_and_can_be_cancelled(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    seen: list[tuple[int, int]] = []

    _read(
        session, account, make_statement(), progress=lambda done, total: seen.append((done, total))
    )

    assert seen == [(1, 2), (2, 2)]
    with pytest.raises(ImportCancelledError):
        _read(session, account, make_statement(), cancelled=lambda: True)


def test_suggests_no_account_for_a_locked_file(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    assert session.importers.suggest_account(make_statement("secret")) is None
    assert session.importers.suggest_account(make_statement()) is None


def test_a_saved_format_reads_the_next_pdf(
    session: FamilySession,
    account: Account,
    make_statement: Callable[..., bytes],
) -> None:
    staged = _read(session, account, make_statement())

    saved = session.importers.formats.save(
        account.id, "Example", staged.mapping, staged.columns, file_type="pdf"
    )

    assert saved.file_type == "pdf"
    again = _read(session, account, make_statement())
    assert (again.layout, again.format_id) == ("saved", saved.id)
