"""Both sides of a transfer between accounts."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.transactions import Transaction

_DAY = date(2026, 1, 2)


@pytest.fixture
def savings(session: FamilySession) -> Account:
    return session.accounts.create("Pot", "cash", "GBP")


def _send(session: FamilySession, source: Account, target: Account) -> Transaction:
    return session.transactions.add(source.id, _DAY, -1000, transfer_account_id=target.id)


def _amounts(session: FamilySession) -> list[int]:
    return sorted(each.amount_minor for each in session.transactions.list().items)


def test_saves_both_sides_and_leaves_them_out_of_totals(
    session: FamilySession, account: Account, savings: Account
) -> None:
    sent = _send(session, account, savings)

    total = session.transactions.list().totals[0]

    assert (sent.transfer_account_name, sent.transfer_amount_minor) == ("Pot", 1000)
    assert sent.category_name == "Transfers / Between my accounts"
    assert _amounts(session) == [-1000, 1000]
    assert not sent.transfer_other_kept
    assert (total.money_in_minor, total.money_out_minor, total.count) == (0, 0, 2)


def test_an_edit_follows_and_a_delete_takes_both(
    session: FamilySession, account: Account, savings: Account
) -> None:
    sent = _send(session, account, savings)

    session.transactions.update(sent.id, amount_minor=-2500)
    assert _amounts(session) == [-2500, 2500]
    session.transactions.delete(sent.id)
    assert _amounts(session) == []


def test_removing_the_link_removes_the_entry_it_made(
    session: FamilySession, account: Account, savings: Account
) -> None:
    sent = _send(session, account, savings)

    changed = session.transactions.update(sent.id, transfer_account_id=None)

    assert changed.transfer_id is None
    assert _amounts(session) == [-1000]


def test_another_currency_needs_its_amount(session: FamilySession, account: Account) -> None:
    euros = session.accounts.create("Euros", "cash", "EUR")
    with pytest.raises(TransactionError):
        _send(session, account, euros)
    assert _amounts(session) == []

    session.transactions.add(
        account.id, _DAY, -1000, transfer_account_id=euros.id, transfer_amount_minor=1150
    )

    assert _amounts(session) == [-1000, 1150]


def test_refuses_the_same_account(session: FamilySession, account: Account) -> None:
    with pytest.raises(TransactionError):
        _send(session, account, account)


def test_money_sent_to_someone_else_is_spending(session: FamilySession, account: Account) -> None:
    others = next(
        each for each in session.categories.list() if each.name == "Sent to or from others"
    )
    session.transactions.add(account.id, _DAY, -1000, category_id=others.id, merchant="Asha")

    assert session.transactions.list().totals[0].money_out_minor == -1000
