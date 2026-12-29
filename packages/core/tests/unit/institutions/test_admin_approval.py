"""What the admin adds is theirs alone until they approve it."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.institutions import InstitutionError

if TYPE_CHECKING:
    from collections.abc import Generator

    import penzo
    from penzo.family._session import FamilySession


@pytest.fixture
def member(c: penzo.Client, session: FamilySession) -> Generator[FamilySession]:
    sam = session.profiles.create("Sam", "adult", date_of_birth=date(1992, 1, 1))
    temporary = session.profiles.reset_password(sam.id)
    with c.family.login("Smith", temporary, sam.id) as signed_in:
        signed_in.change_password(temporary, "another-password-12")
        yield signed_in


def _names(family: FamilySession, kind: str) -> list[str]:
    return [each.name for each in getattr(family, kind).list()]


def test_the_admins_additions_wait_for_approval(
    session: FamilySession, member: FamilySession
) -> None:
    category = session.categories.create("Sailing")
    merchant = session.merchants.create("Corner stall", category.id)
    bank = session.institutions.create("Union", "bank", country="GB")
    assert not category.shared
    assert not merchant.shared
    assert not bank.shared

    notes = str(session.notifications.list())
    added = (("categories", "Sailing"), ("merchants", "Corner stall"), ("institutions", "Union"))
    for kind, name in added:
        assert f"{name} is waiting for approval" in notes
        assert name in _names(session, kind)
        assert name not in _names(member, kind)

    session.categories.approve(category.id)
    session.merchants.approve(merchant.id)
    assert session.institutions.approve("Union", "Union", "bank", country="GB").shared
    for kind, name in added:
        assert name in _names(member, kind)
    assert session.institutions.pending() == []


def test_a_dismissed_bank_stays_the_admins(session: FamilySession, member: FamilySession) -> None:
    session.institutions.create("Union", "bank")
    session.institutions.dismiss("Union")
    assert session.institutions.pending() == []
    assert "Union" in _names(session, "institutions")
    assert "Union" not in _names(member, "institutions")


def test_merging_an_added_bank_removes_it(session: FamilySession) -> None:
    session.institutions.create("Union", "bank")
    session.institutions.create("Guild", "bank")
    with pytest.raises(InstitutionError):
        session.institutions.merge("Union", "Guild")
    session.institutions.merge("Union", "Monzo")
    assert "Union" not in _names(session, "institutions")
    assert [each.name for each in session.institutions.pending()] == ["Guild"]
