from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from penzo.accounts import CurrentAccount
from penzo.institutions import Institution, InstitutionError, InstitutionLimitError

if TYPE_CHECKING:
    from penzo.families import FamilySession


class _AddOn:
    def __init__(self, licensed: bool) -> None:
        self.licensed = licensed

    def family_limit(self) -> int | None:
        return 1

    def custom_institution_limit(self) -> int | None:
        return None if self.licensed else 5

    def institutions(self) -> list[dict[str, Any]]:
        extra = {"name": "Extra Bank", "kind": "bank", "countries": ["GB"]}
        return [extra | {"available": self.licensed}, {"name": "Broken"}]


def _install(session: FamilySession, licensed: bool) -> None:
    session._families._addons = [_AddOn(licensed)]  # type: ignore[list-item]


def _names(session: FamilySession) -> list[str]:
    return [info.name for info in session.institutions.list()]


def test_penzo_ships_five_per_country() -> None:
    assert len(list(Institution)) == 15


def test_add_on_institutions_are_listed_only_when_available(session: FamilySession) -> None:
    session._families._addons = []
    assert "Extra Bank" not in _names(session)
    _install(session, False)
    assert "Extra Bank" not in _names(session)
    _install(session, True)
    assert "Extra Bank" in _names(session)


def test_a_lapsed_licence_keeps_what_is_in_use(session: FamilySession) -> None:
    _install(session, True)
    held = session.accounts.create(CurrentAccount("Old", "GBP", "Extra Bank", country="GB"))
    _install(session, False)

    kept = session.accounts.update(held.id, name="Renamed", institution="Extra Bank")
    assert kept.institution == "Extra Bank"
    assert session.institutions.pending() == []
    with pytest.raises(InstitutionLimitError):
        session.accounts.create(CurrentAccount("No", "GBP", "extra bank", country="GB"))
    with pytest.raises(InstitutionError):
        session.institutions.create("Extra Bank", "bank")


def test_free_allows_five_custom_institutions(session: FamilySession) -> None:
    session._families._addons = []
    institutions = session.institutions
    made = [institutions.create(f"Union {number}", "bank") for number in range(5)]
    with pytest.raises(InstitutionLimitError):
        institutions.create("One more", "bank")
    assert "One more" not in _names(session)

    assert made[0].id is not None
    institutions.delete(made[0].id)
    institutions.create("One more", "bank")

    session.accounts.create(CurrentAccount("Main", "GBP", "Typed", country="GB"))
    with pytest.raises(InstitutionLimitError):
        institutions.approve("Typed", "Typed", "bank")
    assert "Typed" in [each.name for each in institutions.pending()]

    _install(session, True)
    assert institutions.custom_limit() is None
    institutions.approve("Typed", "Typed", "bank")
