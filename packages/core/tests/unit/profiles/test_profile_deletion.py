"""Archiving, permanently deleting, and deleting the family."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import text

from penzo.exports import profile_export
from penzo.families import (
    FamilyHasProfilesError,
    InvalidCredentialsError,
    NotAllowedError,
)
from penzo.profiles import ProfileError, ProfileHasAccountsError

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    import penzo
    from penzo.families import FamilySession
    from penzo.profiles import Profile

_ADMIN = "password123456"
_OWN = "ravis-own-password"


def _member(session: FamilySession, kind: str = "adult") -> tuple[Profile, str]:
    born = date(1990, 1, 1) if kind == "adult" else date(date.today().year - 10, 1, 1)
    profile = session.profiles.create("Ravi", kind, date_of_birth=born)
    return profile, session.profiles.reset_password(profile.id)


def _sign_in(c: penzo.Client, profile: Profile, temporary: str) -> FamilySession:
    member = c.families.login("Smith", temporary, profile.id)
    member.change_password(temporary, _OWN)
    return member


def _with_data(c: penzo.Client, session: FamilySession) -> Iterator[Profile]:
    profile, temporary = _member(session)
    with _sign_in(c, profile, temporary) as member:
        account = member.accounts.create("Ravi's cash", "cash", "GBP")
        member.transactions.add(account.id, date(2026, 1, 1), -100, description="Tea")
        member.categories.create("Fishing")
        assert profile_export(member).content
    yield profile


def _count(session: FamilySession, table: str) -> int:
    with session._sessions()() as db:
        return int(db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one())  # noqa: S608 - fixed table names


def test_an_adult_can_archive_only_themselves(c: penzo.Client, session: FamilySession) -> None:
    profile, temporary = _member(session)
    with _sign_in(c, profile, temporary) as member:
        with pytest.raises(NotAllowedError):
            member.profiles.archive(session.profile_id)
        for wrong in (None, "not-my-password"):
            with pytest.raises(InvalidCredentialsError):
                member.profiles.archive(profile.id, wrong)
        member.profiles.archive(profile.id, _OWN)
    with pytest.raises(InvalidCredentialsError):
        c.families.login("Smith", _OWN, profile.id)


def test_a_junior_cannot_archive_themselves(c: penzo.Client, session: FamilySession) -> None:
    profile, temporary = _member(session, "junior")
    with _sign_in(c, profile, temporary) as member, pytest.raises(NotAllowedError):
        member.profiles.archive(profile.id)


def test_only_an_archived_profile_is_deleted(session: FamilySession) -> None:
    profile, _ = _member(session)
    with pytest.raises(ProfileError, match="Archive"):
        session.profiles.remove(profile.id)


def test_deleting_erases_the_profile_and_its_accounts(
    c: penzo.Client, session: FamilySession
) -> None:
    (profile,) = _with_data(c, session)
    session.profiles.archive(profile.id)
    with pytest.raises(ProfileHasAccountsError):
        session.profiles.remove(profile.id)

    session.profiles.remove(profile.id, delete_accounts=True)

    assert _count(session, "profile") == 1
    for table in ("account", "txn", "txn_line"):
        assert _count(session, table) == 0
    assert "Fishing" not in [each.name for each in session.categories.list()]
    with session._sessions()() as db:
        assert not db.execute(text("SELECT 1 FROM category WHERE name = 'Fishing'")).first()


def test_moved_accounts_keep_their_private_items(c: penzo.Client, session: FamilySession) -> None:
    (profile,) = _with_data(c, session)
    session.profiles.archive(profile.id)

    session.profiles.remove(profile.id, transfer_accounts_to=session.profile_id)

    assert _count(session, "txn") == 1
    assert "Fishing" in [each.name for each in session.categories.list()]


def test_earlier_removals_are_erased_when_the_admin_signs_in(
    c: penzo.Client, session: FamilySession
) -> None:
    profile, _ = _member(session)
    with session._sessions().begin() as db:
        db.execute(
            text("UPDATE profile SET deleted_at = created_at WHERE id = :id"), {"id": profile.id}
        )

    with c.families.login("Smith", _ADMIN) as again:
        assert _count(again, "profile") == 1


def test_the_family_is_deleted_only_when_alone(
    c: penzo.Client, session: FamilySession, folder: Path
) -> None:
    profile, _ = _member(session)
    session.profiles.archive(profile.id)
    with pytest.raises(FamilyHasProfilesError, match="Ravi"):
        session.delete_family(_ADMIN)
    session.profiles.remove(profile.id)
    with pytest.raises(InvalidCredentialsError):
        session.delete_family("not the password")

    session.delete_family(_ADMIN)

    assert session.logged_out
    assert not c.families.list()
    assert not list((folder / "families").iterdir())
