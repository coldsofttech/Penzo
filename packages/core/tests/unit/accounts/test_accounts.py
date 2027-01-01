"""Accounts: privacy, Free limits, read-only, closing, deleting and profile removal."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import (
    AccountError,
    AccountLimitError,
    AccountNotFoundError,
    ReadOnlyAccountError,
)
from penzo.families import NotAllowedError
from penzo.profiles import ProfileError, ProfileHasAccountsError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def _member(c: penzo.Client, session: FamilySession) -> tuple[str, str]:
    profile = session.profiles.create("Ravi", "adult", date_of_birth=date(1992, 3, 1))
    return profile.id, session.profiles.reset_password(profile.id)


def test_create_and_edit(session: FamilySession) -> None:
    account = session.accounts.create(" Main ", "cash", "gbp", institution=" ")

    assert (account.name, account.currency, account.institution) == ("Main", "GBP", None)
    changed = session.accounts.update(account.id, name="Bills", institution="Acme")
    assert (changed.name, changed.institution, changed.read_only) == ("Bills", "Acme", False)


@pytest.mark.parametrize(
    ("name", "kind", "currency"), [("", "current", "GBP"), ("A", "isa", "GBP"), ("A", "cash", "Z")]
)
def test_bad_details_are_refused(
    session: FamilySession, name: str, kind: str, currency: str
) -> None:
    with pytest.raises(AccountError):
        session.accounts.create(name, kind, currency)


def test_free_limits_are_by_group_and_closed_accounts_do_not_count(
    session: FamilySession,
) -> None:
    accounts = session.accounts
    first = accounts.create("A", "savings", "GBP", institution="Acme", country="GB")
    accounts.create("B", "cash", "GBP")
    with pytest.raises(AccountLimitError):
        accounts.create("C", "wallet", "GBP", institution="Acme", country="GB")
    current = accounts.create("D", "current", "GBP", institution="Acme", country="GB")
    with pytest.raises(AccountLimitError):
        accounts.update(current.id, account_type="other")

    accounts.close(first.id)
    accounts.create("C", "wallet", "GBP", institution="Acme", country="GB")
    with pytest.raises(AccountLimitError):
        accounts.reopen(first.id)
    assert [a.name for a in accounts.list()] == ["B", "D", "C"]
    assert len(accounts.list(include_closed=True)) == 4


def test_accounts_over_the_limit_are_read_only(session: FamilySession) -> None:
    class _Pro:
        def __init__(self, host: object | None) -> None:
            pass

        def family_limit(self) -> int | None:
            return None

        def profile_limit(self, profile_type: str) -> int | None:
            return None

        def account_limit(self, group: str, profile_type: str) -> int | None:
            return None

    session._families._addons = [_Pro(None)]  # type: ignore[list-item]
    session.accounts.create("A", "current", "GBP", institution="Acme", country="GB")
    second = session.accounts.create("B", "current", "GBP", institution="Acme", country="GB")
    session._families._addons = []

    assert [a.read_only for a in session.accounts.list()] == [False, True]
    with pytest.raises(ReadOnlyAccountError):
        session.accounts.update(second.id, name="C")
    session.accounts.delete(second.id)
    assert len(session.accounts.list()) == 1


def test_accounts_are_private_and_settled_on_removal(
    c: penzo.Client, session: FamilySession
) -> None:
    mine = session.accounts.create("Mine", "current", "GBP", institution="Acme", country="GB")
    ravi, temporary = _member(c, session)
    with c.families.login("Smith", temporary, ravi) as member:
        member.change_password(temporary, "ravis-own-password")
        with pytest.raises(AccountNotFoundError):
            member.accounts.get(mine.id)
        theirs = member.accounts.create(
            "Theirs", "current", "GBP", institution="Acme", country="GB"
        )

    with pytest.raises(AccountNotFoundError):
        session.accounts.get(theirs.id)
    assert session.accounts.count_for(ravi) == 1
    session.profiles.archive(ravi)
    with pytest.raises(ProfileHasAccountsError):
        session.profiles.remove(ravi)
    with pytest.raises(ProfileError):
        session.profiles.remove(ravi, transfer_accounts_to=ravi)

    session.profiles.remove(ravi, transfer_accounts_to=session.profile_id)
    assert [(a.name, a.read_only) for a in session.accounts.list()] == [
        ("Mine", False),
        ("Theirs", True),
    ]


def test_removal_can_delete_accounts(c: penzo.Client, session: FamilySession) -> None:
    ravi, temporary = _member(c, session)
    with c.families.login("Smith", temporary, ravi) as member:
        member.change_password(temporary, "ravis-own-password")
        member.accounts.create("Theirs", "cash", "GBP")

    session.profiles.archive(ravi)
    session.profiles.remove(ravi, delete_accounts=True)

    assert session.accounts.count_for(ravi) == 0


@pytest.mark.parametrize("kind", ["current", "savings", "credit", "wallet"])
def test_held_accounts_cannot_be_without_an_institution(session: FamilySession, kind: str) -> None:
    accounts = session.accounts
    with pytest.raises(AccountError, match="bank or company is required"):
        accounts.create("A", kind, "GBP", country="GB")
    held = accounts.create("A", kind, "GBP", institution="Acme", country="GB")
    for blank in (None, " "):
        with pytest.raises(AccountError, match="bank or company is required"):
            accounts.update(held.id, institution=blank)
    assert accounts.get(held.id).institution == "Acme"


def test_cash_needs_an_institution_to_become_a_held_account(session: FamilySession) -> None:
    cash = session.accounts.create("Coins", "cash", "GBP")
    with pytest.raises(AccountError, match="bank or company is required"):
        session.accounts.update(cash.id, account_type="savings")
    moved = session.accounts.update(cash.id, account_type="savings", institution="Acme")
    assert (moved.type, moved.institution) == ("savings", "Acme")


def test_only_the_admin_reads_everyones_accounts(c: penzo.Client, session: FamilySession) -> None:
    ravi, password = _member(c, session)
    with c.families.login("Smith", password, ravi) as member:
        member.change_password(password, "ravis-own-password")
        theirs = member.accounts.create("Ravi's cash", "cash", "GBP")
        with pytest.raises(NotAllowedError):
            member.accounts.list(everyone=True)

    assert session.accounts.list() == []
    [seen] = session.accounts.list(everyone=True)
    assert (seen.id, seen.profile_id, seen.read_only) == (theirs.id, ravi, False)
    with pytest.raises(AccountNotFoundError):
        session.accounts.close(theirs.id)
