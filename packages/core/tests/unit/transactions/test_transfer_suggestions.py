"""Pairing opposite amounts across accounts."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.transactions import TransactionLimitError, TransactionNotFoundError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


def _day(number: int) -> date:
    return date(2026, 1, number)


@pytest.fixture
def savings(session: FamilySession) -> Account:
    return session.accounts.create(
        "Savings", "savings", "GBP", institution="Barclays", country="GB"
    )


def _pair(session: FamilySession, one: str, two: str, later: int = 2) -> tuple[str, str]:
    out = session.transactions.add(one, _day(1), -5000, description="Out")
    got = session.transactions.add(two, _day(later), 5000, description="In")
    return out.id, got.id


def test_nothing_is_suggested_without_pro(
    session: FamilySession, account: Account, savings: Account
) -> None:
    out, got = _pair(session, account.id, savings.id)

    assert session.transactions.transfer_suggestions() == ()
    with pytest.raises(TransactionLimitError):
        session.transactions.confirm_transfer(out, got)


def test_the_window_is_three_days_until_changed(
    linking: None, session: FamilySession, account: Account, savings: Account
) -> None:
    _pair(session, account.id, savings.id, later=6)

    assert session.transactions.transfer_suggestions() == ()
    session.transactions.set_transfer_days(5)
    assert len(session.transactions.transfer_suggestions()) == 1


def test_confirming_links_both_and_leaves_them_out_of_totals(
    linking: None, session: FamilySession, account: Account, savings: Account
) -> None:
    out, got = _pair(session, account.id, savings.id)

    session.transactions.confirm_transfer(out, got)

    totals = session.transactions.list().totals[0]
    assert (totals.money_in_minor, totals.money_out_minor) == (0, 0)
    assert session.transactions.get(out).transfer_other_kept
    assert session.transactions.transfer_suggestions() == ()


def test_deleting_one_side_of_a_confirmed_pair_keeps_the_other(
    linking: None, session: FamilySession, account: Account, savings: Account
) -> None:
    out, got = _pair(session, account.id, savings.id)
    session.transactions.confirm_transfer(out, got)

    session.transactions.delete(out)

    assert session.transactions.get(got).transfer_id is None


def test_a_dismissed_pair_does_not_come_back(
    linking: None, session: FamilySession, account: Account, savings: Account
) -> None:
    out, got = _pair(session, account.id, savings.id)

    session.transactions.dismiss_transfer(out, got)

    assert session.transactions.transfer_suggestions() == ()
    with pytest.raises(TransactionNotFoundError):
        session.transactions.confirm_transfer(out, got)


def test_a_card_payment_is_left_out_of_totals_even_alone(
    linking: None, session: FamilySession, account: Account
) -> None:
    session.transactions.add(account.id, _day(1), -5000, description="Credit card payment")

    assert session.transactions.list().totals[0].money_out_minor == 0


def test_a_card_payment_pair_is_filed_as_one(
    linking: None, session: FamilySession, account: Account
) -> None:
    card = session.accounts.create("Card", "credit", "GBP", institution="Amex", country="GB")
    out, got = _pair(session, account.id, card.id)

    assert session.transactions.transfer_suggestions()[0].card_payment
    session.transactions.confirm_transfer(out, got)
    assert session.transactions.get(out).category_name == "Transfers / Card payments"


def test_another_profile_is_suggested_only_when_family_transfers_are_on(
    linking: None, session: FamilySession, account: Account
) -> None:
    profile = session.profiles.create("Sam", "junior", date_of_birth=date(2016, 1, 1))
    admin = session.profile_id
    session._profile_id = profile.id
    pocket = session.accounts.create("Pocket", "cash", "GBP").id
    got = session.transactions.add(pocket, _day(1), 5000, description="Secret").id
    session._profile_id = admin
    out = session.transactions.add(account.id, _day(1), -5000).id

    assert session.transactions.transfer_suggestions() == ()
    session.set_family_transfers(True)
    found = session.transactions.transfer_suggestions()[0]
    assert (found.to_account_name, found.to_description, found.to_family) == (
        "Pocket (Sam)",
        "",
        True,
    )
    session.transactions.confirm_transfer(out, got)
    assert session.transactions.list().totals[0].money_out_minor == -5000
