"""The fee and rate of a transfer between currencies."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionError, TransactionFilter

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.transactions import Transaction

_DAY = date(2026, 1, 2)


@pytest.fixture
def rupees(session: FamilySession) -> str:
    return session.accounts.create("Rupees", "cash", "INR").id


def _send(session: FamilySession, account: Account, target: str, **terms: object) -> Transaction:
    return session.transactions.add(
        account.id,
        _DAY,
        -100_000,
        transfer_account_id=target,
        **terms,  # type: ignore[arg-type]
    )


def _spent(session: FamilySession) -> dict[str, int]:
    """Money out by currency, checking that every report agrees."""
    page = session.transactions.list()
    totals = {each.currency: -each.money_out_minor for each in page.totals}
    flows = {each.currency: each.money_out_minor for each in session.transactions.money()}
    categories = {each.currency: each.spent_minor for each in session.transactions.spending()}
    spent = {currency: total for currency, total in totals.items() if total}
    assert flows.keys() <= spent.keys() | {"GBP", "INR"}
    assert {k: v for k, v in flows.items() if v} == spent == categories
    return spent


def _fee_entry(session: FamilySession) -> Transaction:
    (found,) = [each for each in session.transactions.list().items if each.fee_of_id]
    return found


def _net(session: FamilySession, account_id: str) -> int | None:
    found = session.accounts.get(account_id)
    assert found is not None
    return found.net_minor


def test_the_fee_has_its_own_entry_that_counts_towards_nothing(
    session: FamilySession, account: Account, rupees: str
) -> None:
    sent = _send(session, account, rupees, transfer_amount_minor=10_447_500, transfer_fee_minor=500)

    entry = _fee_entry(session)
    assert (sent.amount_minor, sent.transfer_fee_minor) == (-100_000, 500)
    assert sent.transfer_rate == Decimal("105")
    assert (sent.fee_id, entry.fee_of_id) == (entry.id, sent.id)
    assert (entry.account_id, entry.amount_minor) == (account.id, -500)
    assert entry.category_name == "Transfers / FX fee"
    assert (entry.transfer_id, entry.transfer_fee_minor) == (None, None)
    assert _spent(session) == {}
    assert _net(session, account.id) == -100_000
    filed = session.transactions.list(TransactionFilter(category_id=entry.category_id))
    assert [each.id for each in filed.items] == [entry.id]
    (other,) = [t for t in session.transactions.list().items if t.id not in (sent.id, entry.id)]
    assert other.fee_id is None


def test_the_fee_entry_is_changed_only_through_its_transfer(
    session: FamilySession, account: Account, rupees: str
) -> None:
    sent = _send(session, account, rupees, transfer_amount_minor=10_000_000, transfer_fee_minor=500)
    entry = _fee_entry(session)

    assert session.transactions.update(entry.id, note="Wise").note == "Wise"
    for change in ({"amount_minor": -900}, {"description": "Other"}, {"transfer_fee_minor": 9}):
        with pytest.raises(TransactionError):
            session.transactions.update(entry.id, **change)
    with pytest.raises(TransactionError):
        session.transactions.add(account.id, _DAY, -5, category_id=entry.category_id)

    session.transactions.delete(entry.id)
    kept = session.transactions.get(sent.id)
    assert (kept.transfer_fee_minor, kept.fee_id) == (None, None)
    assert kept.transfer_rate == Decimal("100")


def test_the_entry_follows_the_transfer_and_goes_with_it(
    session: FamilySession, account: Account, rupees: str
) -> None:
    sent = _send(session, account, rupees, transfer_amount_minor=10_000_000, transfer_fee_minor=500)

    later = date(2026, 2, 3)
    session.transactions.update(sent.id, date=later, transfer_fee_minor=700)
    entry = _fee_entry(session)
    assert (entry.date, entry.amount_minor) == (later, -700)

    session.transactions.delete(sent.id)

    assert session.transactions.list().total_count == 0


def test_a_rate_gives_the_amount_received(
    session: FamilySession, account: Account, rupees: str
) -> None:
    sent = _send(session, account, rupees, transfer_rate="105.25", transfer_fee_minor=500)

    assert sent.transfer_amount_minor == 10_472_375
    assert sent.transfer_rate == Decimal("105.25")


def test_entered_from_the_receiving_side_the_sender_carries_the_fee(
    session: FamilySession, account: Account, rupees: str
) -> None:
    got = session.transactions.add(
        rupees,
        _DAY,
        10_447_500,
        transfer_account_id=account.id,
        transfer_rate="105",
        transfer_fee_minor=500,
    )

    assert got.transfer_amount_minor == -100_000
    assert (got.transfer_fee_minor, got.transfer_rate) == (500, Decimal("105"))
    assert _spent(session) == {}


def test_editing_either_side_changes_or_removes_the_fee(
    session: FamilySession, account: Account, rupees: str
) -> None:
    sent = _send(session, account, rupees, transfer_amount_minor=10_000_000)
    (other,) = [t for t in session.transactions.list().items if t.id != sent.id]

    changed = session.transactions.update(other.id, transfer_fee_minor=1000)
    assert changed.transfer_fee_minor == 1000
    assert _fee_entry(session).amount_minor == -1000
    again = session.transactions.update(sent.id, transfer_rate=Decimal("100"))
    assert (again.transfer_amount_minor, again.transfer_fee_minor) == (9_900_000, 1000)

    removed = session.transactions.update(sent.id, transfer_fee_minor=0)
    assert removed.transfer_fee_minor is None
    assert _spent(session) == {}


@pytest.mark.parametrize(
    "terms",
    [
        {"transfer_fee_minor": -1},
        {"transfer_fee_minor": 100_000},
        {"transfer_rate": "0"},
        {"transfer_rate": 1.5},
        {"transfer_rate": "abc"},
        {"transfer_rate": "2", "transfer_amount_minor": 5},
    ],
)
def test_a_bad_fee_or_rate_saves_nothing(
    session: FamilySession, account: Account, rupees: str, terms: dict[str, object]
) -> None:
    given = {"transfer_amount_minor": 10_000_000} | terms
    if "transfer_rate" in terms and "transfer_amount_minor" not in terms:
        del given["transfer_amount_minor"]

    with pytest.raises(TransactionError):
        _send(session, account, rupees, **given)

    assert session.transactions.list().total_count == 0


def test_only_a_transfer_between_currencies_has_a_fee(
    session: FamilySession, account: Account
) -> None:
    pounds = session.accounts.create("Jar", "cash", "GBP").id

    with pytest.raises(TransactionError):
        _send(session, account, pounds, transfer_fee_minor=500)
    with pytest.raises(TransactionError):
        session.transactions.add(account.id, _DAY, -100, transfer_fee_minor=5)


def test_unlinking_forgets_the_fee(session: FamilySession, account: Account, rupees: str) -> None:
    sent = _send(session, account, rupees, transfer_amount_minor=10_000_000, transfer_fee_minor=500)

    alone = session.transactions.update(sent.id, transfer_account_id=None)

    assert alone.transfer_fee_minor is None
