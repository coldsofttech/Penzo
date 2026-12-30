from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.accounts import CurrentAccount, SavingsAccount
from penzo.notifications import NotificationKind, NotificationNotFoundError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def _open(session: FamilySession, name: str, kind: type = CurrentAccount) -> None:
    session.accounts.create(kind(name, "GBP", name, country="GB"))


def test_a_typed_name_notifies_once_and_can_be_read(session: FamilySession) -> None:
    _open(session, "Pen")
    [first] = session.notifications.list()
    assert (first.kind, first.read, first.resolved) == (NotificationKind.APPROVAL, False, False)
    assert first.title == "Pen is waiting for approval"
    assert first.text == "Added by you \u00b7 United Kingdom"

    session.notifications.mark_read(first.id)
    [again] = session.notifications.list()
    assert (again.id, again.read) == (first.id, True)
    with pytest.raises(NotificationNotFoundError):
        session.notifications.mark_read("00000000-0000-4000-8000-000000000000")


def test_decisions_stay_as_history(session: FamilySession) -> None:
    _open(session, "Pen")
    _open(session, "Jar", SavingsAccount)
    session.institutions.dismiss("Jar")  # never listed beforehand
    session.institutions.merge("Pen", "Monzo")

    found = session.notifications.list()
    assert all(each.resolved and each.read for each in found)
    assert {each.outcome for each in found} == {"Dismissed", "Merged into Monzo"}
    assert {each.title for each in found} == {"Jar was dismissed", "Pen was merged"}
    session.notifications.mark_all_read()
    assert all(each.read for each in session.notifications.list())


def test_other_profiles_see_none_of_the_admins(c: penzo.Client, session: FamilySession) -> None:
    ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    temporary = session.profiles.reset_password(ravi.id)
    with c.families.login("Smith", temporary, ravi.id) as member:
        member.change_password(temporary, "another-password-12")
        _open(member, "Jar")
        assert member.notifications.list() == []
    [told] = session.notifications.list()
    assert "Ravi" in told.text
    with (
        c.families.login("Smith", "another-password-12", ravi.id) as member,
        pytest.raises(NotificationNotFoundError),
    ):
        member.notifications.mark_read(told.id)


def test_an_approved_name_says_so(session: FamilySession) -> None:
    _open(session, "Pen")
    session.institutions.approve("Pen", "Pen", "company")
    [done] = session.notifications.list()
    assert (done.title, done.outcome) == ("Pen was approved", "Approved")


def test_a_finished_export_is_told_and_stays(session: FamilySession) -> None:
    session.notifications.add_export("money.csv")
    session.notifications.add_export("all.zip", "The file could not be saved there.")

    found = {each.title: each for each in session.notifications.list()}
    done, failed = found["Export complete"], found["Export failed"]

    assert (done.title, done.text) == ("Export complete", "money.csv was saved.")
    assert (failed.title, failed.resolved, failed.read) == ("Export failed", False, False)
    assert done.kind is NotificationKind.EXPORT
    assert (done.outcome, failed.outcome) == ("Completed", "Failed")
