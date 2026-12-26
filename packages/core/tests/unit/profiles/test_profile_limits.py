from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.family import ReadOnlyFamilyError
from penzo.profiles import ProfileError, ProfileLimitError, ProfileType, ReadOnlyProfileError
from penzo.profiles._table import _ProfileRow

if TYPE_CHECKING:
    import penzo
    from penzo.family import FamilySession


def junior_born(years: int) -> date:
    return date(date.today().year - years, 1, 1)


def make_adult_junior(session: FamilySession) -> str:
    """Add a junior, then move their birthday back as if they had grown up."""
    junior = session.profiles.create("Kid", "junior", date_of_birth=junior_born(10))
    with session._sessions().begin() as db:
        db.get(_ProfileRow, junior.id).date_of_birth = junior_born(19)  # type: ignore[union-attr]
    return junior.id


def test_free_allows_two_adults_and_one_junior(session: FamilySession) -> None:
    session.profiles.create("A", "adult")
    session.profiles.create("B", "adult")
    session.profiles.create("Kid", "junior", date_of_birth=junior_born(10))

    with pytest.raises(ProfileLimitError):
        session.profiles.create("C", "adult")
    with pytest.raises(ProfileLimitError):
        session.profiles.create("Kid 2", "junior", date_of_birth=junior_born(8))
    assert len(session.profiles.list()) == 3


def test_pro_is_unlimited(plan: dict[str, int | None], session: FamilySession) -> None:
    plan["adult"] = None
    for name in "ABCD":
        session.profiles.create(name, "adult")
    assert len(session.profiles.list()) == 4


def test_archived_profiles_do_not_count(session: FamilySession) -> None:
    first = session.profiles.create("A", "adult")
    session.profiles.create("B", "adult")
    session.profiles.archive(first.id)
    third = session.profiles.create("C", "adult")

    assert [p.name for p in session.profiles.list()] == ["B", "C"]
    assert len(session.profiles.list(include_archived=True)) == 3
    with pytest.raises(ProfileLimitError):
        session.profiles.unarchive(first.id)
    session.profiles.remove(third.id)
    assert session.profiles.unarchive(first.id).archived_at is None


def test_conversion_without_a_slot_is_read_only_until_one_frees(
    session: FamilySession,
) -> None:
    kid = make_adult_junior(session)
    first = session.profiles.create("A", "adult")
    session.profiles.create("B", "adult")

    assert [p.id for p in session.profiles.due_for_adulthood()] == [kid]
    assert session.profiles.due_for_adulthood(junior_born(5)) == []
    assert session.profiles.convert_to_adult(kid).type is ProfileType.ADULT
    assert session.profiles.is_read_only(kid)
    with pytest.raises(ReadOnlyProfileError):
        session.profiles.rename(kid, "Grown")

    session.profiles.archive(first.id)
    assert not session.profiles.is_read_only(kid)


def test_only_a_grown_junior_can_be_converted(session: FamilySession) -> None:
    adult = session.profiles.create("A", "adult")
    child = session.profiles.create("Kid", "junior", date_of_birth=junior_born(10))
    for profile_id in (adult.id, child.id):
        with pytest.raises(ProfileError):
            session.profiles.convert_to_adult(profile_id)


def test_a_read_only_family_refuses_profile_changes(
    plan: dict[str, int | None], c: penzo.Client
) -> None:
    plan["family"] = 2
    c.family.create("First", "password123456")
    c.family.create("Second", "password123456")
    plan["family"] = 1

    with c.family.unlock("Second", "password123456") as session:
        assert session.profiles.list() == []
        with pytest.raises(ReadOnlyFamilyError):
            session.profiles.create("A", "adult")
        with pytest.raises(ReadOnlyFamilyError):
            session.set_tax_region("US")
