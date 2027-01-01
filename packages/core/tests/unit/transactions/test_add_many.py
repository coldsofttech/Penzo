from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import CashAccount
from penzo.transactions import NewTransaction, TransactionError

if TYPE_CHECKING:
    from penzo.families import FamilySession


def test_adds_the_same_as_one_at_a_time(session: FamilySession) -> None:
    one = session.accounts.create(CashAccount("One", "GBP"))
    many = session.accounts.create(CashAccount("Many", "GBP"))
    session.transactions.add(one.id, date(2026, 1, 2), -1250, description="Tesco")

    added = session.transactions.add_many(
        many.id, [NewTransaction(date(2026, 1, 2), -1250, description="Tesco")]
    )

    by_account = {each.account_id: each for each in session.transactions.list().items}
    first, second = by_account[one.id], by_account[many.id]
    assert added == 1
    assert (second.merchant, second.category_id, second.amount_minor) == (
        first.merchant,
        first.category_id,
        first.amount_minor,
    )


def test_adds_nothing_when_one_is_not_allowed(session: FamilySession) -> None:
    account = session.accounts.create(CashAccount("Wallet", "GBP"))
    entries = [NewTransaction(date(2026, 1, 2), -100), NewTransaction(date(2026, 1, 3), 0)]

    with pytest.raises(TransactionError):
        session.transactions.add_many(account.id, entries)

    assert session.transactions.list().items == ()
    assert session.transactions.add_many(account.id, []) == 0
