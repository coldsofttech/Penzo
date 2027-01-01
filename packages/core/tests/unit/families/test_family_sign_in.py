from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.families import (
    FamilyError,
    InvalidCredentialsError,
    NotAllowedError,
    PasswordChangeRequiredError,
    TooManyAttemptsError,
)
from penzo.profiles import ProfileError

if TYPE_CHECKING:
    from collections.abc import Callable

    import penzo
    from penzo.families import FamilySession

PASSWORD = "password123456"  # noqa: S105 - test value
OWN = "members-own-password"


def add_member(session: FamilySession) -> tuple[str, str]:
    """Add a member and return their ID and temporary password."""
    profile = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    return profile.id, session.profiles.reset_password(profile.id)


def test_the_creator_is_the_admin(c: penzo.Client) -> None:
    family = c.families.create("Smith", PASSWORD, "Asha", date(1990, 1, 1)).family

    [admin] = c.families.sign_ins(family.id)
    assert (admin.name, admin.is_admin) == ("Asha", True)
    for profile_id in (None, admin.id):
        with c.families.login("Smith", PASSWORD, profile_id) as session:
            assert (session.is_admin, session.profile_id) == (True, admin.id)


def test_an_admin_name_is_required(c: penzo.Client) -> None:
    with pytest.raises(ProfileError):
        c.families.create("Smith", PASSWORD, "  ", date(1990, 1, 1))
    assert c.families.list() == []


def test_a_member_replaces_the_temporary_password(c: penzo.Client, session: FamilySession) -> None:
    member, temporary = add_member(session)

    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", PASSWORD, member)
    with c.families.login("Smith", temporary, member) as theirs:
        assert (theirs.is_admin, theirs.must_change_password) == (False, True)
        with pytest.raises(PasswordChangeRequiredError):
            theirs.profiles.list()
        with pytest.raises(FamilyError):
            theirs.change_password(temporary, temporary)
        theirs.change_password(temporary, OWN)
        assert not theirs.must_change_password
        assert len(theirs.profiles.list()) == 2

    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", temporary, member)
    c.families.login("Smith", OWN, member).logout()
    c.families.login("Smith", PASSWORD).logout()


def test_a_member_manages_only_themselves(c: penzo.Client, session: FamilySession) -> None:
    member, temporary = add_member(session)
    admin = session.profile_id

    with c.families.login("Smith", temporary, member) as theirs:
        theirs.change_password(temporary, OWN)
        theirs.profiles.update(member, name="Ravi K", avatar="bird")
        born = date(1991, 2, 3)
        changed = theirs.profiles.update(member, tax_region="US", date_of_birth=born)
        assert (changed.tax_region, changed.date_of_birth) == ("US", born)
        for attempt in (
            lambda: theirs.profiles.create("X", "adult", date_of_birth=date(1990, 1, 1)),
            lambda: theirs.profiles.rename(admin, "Me"),
            lambda: theirs.profiles.set_tax_region(admin, "US"),
            lambda: theirs.profiles.archive(admin),
            lambda: theirs.profiles.remove(admin),
            lambda: theirs.profiles.reset_password(admin),
            lambda: theirs.set_tax_region("US"),
            lambda: theirs.set_main_currency("USD"),
            lambda: theirs.new_recovery_key(OWN),
        ):
            with pytest.raises(NotAllowedError):
                attempt()

    assert [p.name for p in c.families.sign_ins(session.family.id)] == ["Admin", "Ravi K"]


def test_a_junior_changes_only_name_and_avatar(c: penzo.Client, session: FamilySession) -> None:
    born = date(date.today().year - 10, 1, 1)
    junior = session.profiles.create("Kid", "junior", date_of_birth=born).id
    temporary = session.profiles.reset_password(junior)

    with c.families.login("Smith", temporary, junior) as theirs:
        theirs.change_password(temporary, OWN)
        theirs.profiles.update(junior, name="Kiddo", avatar="bird")
        attempts: tuple[Callable[[], object], ...] = (
            lambda: theirs.profiles.set_tax_region(junior, "US"),
            lambda: theirs.profiles.set_date_of_birth(junior, date(1990, 1, 1)),
        )
        for attempt in attempts:
            with pytest.raises(NotAllowedError):
                attempt()


def test_the_admin_cannot_be_removed_or_reset(session: FamilySession) -> None:
    for attempt in (
        session.profiles.archive,
        session.profiles.remove,
        session.profiles.reset_password,
    ):
        with pytest.raises(ProfileError):
            attempt(session.profile_id)


def test_archived_and_removed_profiles_cannot_sign_in(
    c: penzo.Client, session: FamilySession
) -> None:
    member, temporary = add_member(session)

    session.profiles.archive(member)
    assert len(c.families.sign_ins(session.family.id)) == 1
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", temporary, member)

    _, fresh = session.profiles.unarchive(member)
    assert fresh is not None
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", temporary, member)
    with c.families.login("Smith", fresh, member) as restored:
        assert restored.must_change_password
    assert session.profiles.unarchive(member)[1] is None

    session.profiles.archive(member)
    session.profiles.remove(member)
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", fresh, member)


def test_a_reset_replaces_a_locked_out_password(c: penzo.Client, session: FamilySession) -> None:
    member, temporary = add_member(session)
    for _ in range(5):
        with pytest.raises(InvalidCredentialsError):
            c.families.login("Smith", "wrong", member)
    with pytest.raises(TooManyAttemptsError):
        c.families.login("Smith", temporary, member)

    c.families.login("Smith", PASSWORD).logout()
    fresh = session.profiles.reset_password(member)
    assert fresh != temporary
    c.families.login("Smith", fresh, member).logout()
