"""The sample PDF statements that are locked or large."""

# ruff: noqa: S106 - the made-up password of a sample file

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from penzo.importers import PasswordRequiredError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession

_FIXTURES = Path(__file__).parents[2] / "fixtures"


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")


def _amounts(count: int | None = None) -> list[int]:
    """The amounts, in pence, of the CSV the PDFs were written from."""
    with (_FIXTURES / "statement_large.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))[:count]
    return [int(Decimal(row["Amount"]) * 100) for row in rows]


def test_a_large_statement_reads_every_row(session: FamilySession, account: Account) -> None:
    path = _FIXTURES / "statement_large.pdf"

    staged = session.importers.read(account.id, path)

    assert [row.amount_minor for row in staged.rows] == _amounts()


def test_a_locked_statement_needs_its_password(session: FamilySession, account: Account) -> None:
    path = _FIXTURES / "statement_locked.pdf"
    with pytest.raises(PasswordRequiredError):
        session.importers.read(account.id, path)

    staged = session.importers.read(account.id, path, password="penzo-demo-password")

    assert [row.amount_minor for row in staged.rows] == _amounts(12)
