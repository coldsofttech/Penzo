from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import CreditAccount, CurrentAccount, SavingsAccount
from penzo.countries import Country
from penzo.families import NotAllowedError
from penzo.institutions import InstitutionError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def _open(session: FamilySession, name: str, institution: str, kind: type = CurrentAccount) -> None:
    # The free plan allows one account of each type.
    session.accounts.create(kind(name, "GBP", institution, country="GB"))


def _names(session: FamilySession) -> list[str]:
    return [account.institution or "" for account in session.accounts.list()]


def test_typed_names_wait_until_approved(session: FamilySession) -> None:
    institutions = session.institutions
    _open(session, "One", "pen")
    _open(session, "Two", "PEN", SavingsAccount)
    _open(session, "Three", "Monzo", CreditAccount)
    [waiting] = institutions.pending()
    assert (waiting.name, waiting.countries, len(waiting.profiles)) == ("pen", (Country.GB,), 1)

    made = institutions.approve("PEN", "Penzo Bank", "bank", country="GB")
    assert made.custom
    assert institutions.pending() == []
    assert sorted(_names(session)) == ["Monzo", "Penzo Bank", "Penzo Bank"]


def test_merge_and_dismiss(session: FamilySession) -> None:
    institutions = session.institutions
    _open(session, "One", "Monso")
    _open(session, "Two", "Jar", SavingsAccount)
    for bad in (("Jar", "Nowhere"), ("Monzo", "HSBC")):
        with pytest.raises(InstitutionError):
            institutions.merge(*bad)

    institutions.merge("monso", "monzo")
    institutions.dismiss("Jar")
    assert institutions.pending() == []
    assert sorted(_names(session)) == ["Jar", "Monzo"]


def test_only_the_admin_reviews(c: penzo.Client, session: FamilySession) -> None:
    ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    temporary = session.profiles.reset_password(ravi.id)
    with c.families.login("Smith", temporary, ravi.id) as member:
        member.change_password(temporary, "another-password-12")
        _open(member, "Mine", "Jar")
        with pytest.raises(NotAllowedError):
            member.institutions.pending()
        with pytest.raises(NotAllowedError):
            member.institutions.dismiss("Jar")
    assert [each.profiles for each in session.institutions.pending()] == [("Ravi",)]
