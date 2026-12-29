"""Money sent from one profile to another."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import AccountNotFoundError
from penzo.transactions import LockedValueError

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession
    from penzo.transactions import Transaction

_DAY = date(2026, 1, 2)


@pytest.fixture
def junior(session: FamilySession) -> str:
    """A junior's account, added while signed in as the junior."""
    profile = session.profiles.create("Sam", "junior", date_of_birth=date(2016, 1, 1))
    admin = session.profile_id
    session._profile_id = profile.id
    account_id = session.accounts.create("Pocket", "cash", "GBP").id
    session._profile_id = admin
    return account_id


def _send(session: FamilySession, account: Account, target: str) -> Transaction:
    return session.transactions.add(account.id, _DAY, -1000, transfer_account_id=target)


def test_nothing_is_offered_until_the_admin_turns_it_on(
    session: FamilySession, account: Account, junior: str
) -> None:
    names = [each.name for each in session.categories.list()]

    assert "Between family accounts" not in names
    assert session.accounts.transfer_targets() == ()
    with pytest.raises(AccountNotFoundError):
        _send(session, account, junior)


def test_both_sides_count_per_person_and_not_for_the_family(
    session: FamilySession, account: Account, junior: str
) -> None:
    session.set_family_transfers(True)
    assert "Between family accounts" in [each.name for each in session.categories.list()]
    assert [each.owner_name for each in session.accounts.transfer_targets()] == ["Sam"]

    sent = _send(session, account, junior)

    assert sent.transfer_account_name == "Pocket (Sam)"
    assert sent.category_name == "Transfers / Between family accounts"
    assert session.transactions.list().totals[0].money_out_minor == -1000
    everyone = session.transactions.list(everyone=True).totals[0]
    assert (everyone.money_in_minor, everyone.money_out_minor, everyone.count) == (0, 0, 2)


def test_only_the_sender_changes_or_deletes(
    session: FamilySession, account: Account, junior: str
) -> None:
    session.set_family_transfers(True)
    sent = _send(session, account, junior)
    admin = session.profile_id
    session._profile_id = next(each.id for each in session.profiles.list() if each.name == "Sam")
    got = session.transactions.list().items[0]

    assert (got.transfer_received, got.amount_minor) == (True, 1000)
    assert session.transactions.update(got.id, note="Thanks").note == "Thanks"
    with pytest.raises(LockedValueError):
        session.transactions.update(got.id, amount_minor=5000)
    with pytest.raises(LockedValueError):
        session.transactions.delete(got.id)
    session._profile_id = admin

    session.transactions.delete(sent.id)
    assert session.transactions.list(everyone=True).total_count == 0
    session.set_family_transfers(False)
    with pytest.raises(AccountNotFoundError):
        _send(session, account, junior)
