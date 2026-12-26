from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import CurrentAccount
from penzo.countries import Country
from penzo.family import NotAllowedError
from penzo.institutions import (
    DuplicateInstitutionError,
    InstitutionError,
    InstitutionKind,
    InstitutionNotFoundError,
)

if TYPE_CHECKING:
    import penzo
    from penzo.family import FamilySession


def _account_institution(session: FamilySession) -> str | None:
    return session.accounts.list()[0].institution


def test_create_rename_and_delete(session: FamilySession) -> None:
    institutions = session.institutions
    made = institutions.create(" My Union ", "building_society", country="US")
    assert (made.name, made.kind, made.country, made.custom) == (
        "My Union",
        InstitutionKind.BUILDING_SOCIETY,
        Country.US,
        True,
    )
    assert made in institutions.list()
    assert made.id is not None
    session.accounts.create(CurrentAccount("Main", "GBP", "my union", country="GB"))

    renamed = institutions.update(made.id, name="Our Union", country=None)
    assert (renamed.name, renamed.country) == ("Our Union", None)
    assert _account_institution(session) == "Our Union"

    institutions.delete(made.id)
    assert _account_institution(session) == "Our Union"
    assert "Our Union" not in [p.name for p in institutions.list()]
    with pytest.raises(InstitutionNotFoundError):
        institutions.update(made.id, name="Again")


def test_names_and_details_are_checked(session: FamilySession) -> None:
    institutions = session.institutions
    institutions.create("Union", InstitutionKind.BANK)
    for name in ("HSBC", "union"):
        with pytest.raises(DuplicateInstitutionError):
            institutions.create(name, "bank")
    for bad in ({"name": " "}, {"kind": "shop"}, {"country": "XX"}):
        with pytest.raises(InstitutionError):
            institutions.create(**{"name": "New", "kind": "bank"} | bad)


def test_split_moves_accounts_to_the_default(session: FamilySession) -> None:
    institutions = session.institutions
    both = institutions.create("Lloyds/Halifax", "bank")
    assert both.id is not None
    session.accounts.create(CurrentAccount("Main", "GBP", both.name, country="GB"))
    for into, default in (
        (("Lloyds", "Lloyds"), "Lloyds"),
        (("Lloyds", "Nowhere"), "Lloyds"),
        (("Lloyds", "Halifax"), "HSBC"),
        (("Lloyds", "Lloyds/Halifax"), "Lloyds"),
    ):
        with pytest.raises(InstitutionError):
            institutions.split(both.id, into, default=default)

    institutions.split(both.id, ("Lloyds", "Halifax"), default="halifax")
    assert _account_institution(session) == "Halifax"
    assert both.name not in [p.name for p in institutions.list()]


def test_only_the_admin_can_change_institutions(c: penzo.Client, session: FamilySession) -> None:
    made = session.institutions.create("Union", "bank")
    made_id = made.id
    assert made_id is not None
    ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    temporary = session.profiles.reset_password(ravi.id)
    with c.family.login("Smith", temporary, ravi.id) as member:
        member.change_password(temporary, "another-password-12")
        assert made in member.institutions.list()
        for change in (
            lambda: member.institutions.create("Mine", "bank"),
            lambda: member.institutions.update(made_id, name="Mine"),
            lambda: member.institutions.delete(made_id),
        ):
            with pytest.raises(NotAllowedError):
                change()
