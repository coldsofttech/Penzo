"""Without Pro an account holds one currency."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import AccountLimitError
from penzo.transactions import TransactionError

if TYPE_CHECKING:
    from penzo.families import FamilySession


def test_free_cannot_add_a_currency(session: FamilySession) -> None:
    account = session.accounts.create("Cash", "cash", "GBP")

    with pytest.raises(AccountLimitError):
        session.accounts.set_currencies(account.id, [{"currency": "INR"}])
    assert session.accounts.set_currencies(account.id, []).currencies == ("GBP",)
    with pytest.raises(TransactionError):
        session.transactions.add(account.id, date(2026, 1, 2), -100, currency="INR")


def test_daily_totals_count_what_the_totals_count(session: FamilySession) -> None:
    account = session.accounts.create("Cash", "cash", "GBP")
    day = date(2026, 1, 2)
    session.transactions.add(account.id, day, -100)
    session.transactions.add(account.id, day, 250)

    (found,) = session.transactions.daily_totals()

    assert (found.date, found.currency) == (day, "GBP")
    assert (found.money_in_minor, found.money_out_minor) == (250, -100)
