from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from penzo.profiles import (
    DuplicateProfileError,
    Profile,
    ProfileError,
    ProfileType,
    TaxRegion,
)

if TYPE_CHECKING:
    from penzo.families import FamilySession


def years_ago(years: int) -> date:
    today = date.today()
    return date(today.year - years, 1, 1)


def test_create_and_read_back_a_profile(session: FamilySession) -> None:
    born = date(1990, 5, 17)
    created = session.profiles.create("  Asha ", "adult", date_of_birth=born, avatar="bird")

    assert created.name == "Asha"
    assert created.type is ProfileType.ADULT
    assert created.tax_region is TaxRegion.UK
    assert created.avatar == "bird"
    assert session.profiles.get(created.id) == created
    assert session.profiles.list()[1:] == [created]
    assert "date_of_birth" not in repr(created)


def test_new_profiles_take_the_family_tax_region(
    plan: dict[str, int | None], session: FamilySession
) -> None:
    plan["adult"] = None
    session.set_tax_region("IN")
    assert session.tax_region is TaxRegion.INDIA
    assert (
        session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1)).tax_region
        is TaxRegion.INDIA
    )
    assert (
        session.profiles.create(
            "Sam", "adult", date_of_birth=date(1990, 1, 1), tax_region="US"
        ).tax_region
        is TaxRegion.US
    )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"profile_type": "junior", "date_of_birth": None}, "date of birth is needed"),
        ({"profile_type": "adult", "date_of_birth": None}, "date of birth is needed"),
        ({"profile_type": "junior", "date_of_birth": years_ago(30)}, "under 18"),
        ({"profile_type": "adult", "date_of_birth": years_ago(5)}, "under 18"),
        ({"profile_type": "adult", "date_of_birth": date(1800, 1, 1)}, "not possible"),
        ({"profile_type": "adult", "date_of_birth": "1990-01-01"}, "must be a date"),
        ({"profile_type": "teen"}, "Type must be one of"),
        ({"profile_type": "adult", "tax_region": "FR"}, "Tax region must be one of"),
        ({"profile_type": "adult", "avatar": "../x"}, "Unknown avatar"),
    ],
)
def test_invalid_details_are_refused(
    session: FamilySession, kwargs: dict[str, object], message: str
) -> None:
    details = {"date_of_birth": date(1990, 1, 1), **kwargs}
    with pytest.raises(ProfileError, match=message):
        session.profiles.create("Asha", **details)  # type: ignore[arg-type]
    assert [p.id for p in session.profiles.list()] == [session.profile_id]


def test_names_are_unique_and_can_be_reused_after_removal(
    plan: dict[str, int | None], session: FamilySession
) -> None:
    plan["adult"] = None
    first = session.profiles.create("Asha", "adult", date_of_birth=date(1990, 1, 1))
    with pytest.raises(DuplicateProfileError):
        session.profiles.create("ASHA", "adult", date_of_birth=date(1990, 1, 1))
    other = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    with pytest.raises(DuplicateProfileError):
        session.profiles.rename(other.id, "asha")

    session.profiles.archive(first.id)
    session.profiles.remove(first.id)
    assert session.profiles.get(first.id) is None
    assert session.profiles.rename(other.id, "Asha").name == "Asha"
    with pytest.raises(ProfileError, match="not found"):
        session.profiles.remove(first.id)


def test_details_can_be_changed(session: FamilySession) -> None:
    profile = session.profiles.create("Asha", "adult", date_of_birth=date(1990, 1, 1))
    session.profiles.set_avatar(profile.id, "car")
    session.profiles.set_tax_region(profile.id, TaxRegion.US)
    changed = session.profiles.set_date_of_birth(profile.id, date(1990, 1, 1))

    assert (changed.avatar, changed.tax_region) == ("car", TaxRegion.US)
    with pytest.raises(ProfileError, match="date of birth is needed"):
        session.profiles.set_date_of_birth(profile.id, None)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("on", "age"),
    [(date(2026, 2, 28), 17), (date(2026, 3, 1), 18), (date(2028, 2, 29), 20)],
)
def test_age_is_worked_out_for_a_stated_date(on: date, age: int) -> None:
    profile = Profile(
        id="x",
        name="Leap",
        type=ProfileType.ADULT,
        avatar="star",
        tax_region=TaxRegion.UK,
        created_at=None,  # type: ignore[arg-type]
        date_of_birth=date(2008, 2, 29),
    )
    assert profile.age_on(on) == age


def test_database_errors_do_not_echo_stored_values(session: FamilySession) -> None:
    with pytest.raises(SQLAlchemyError) as failed, session._sessions().begin() as db:
        db.execute(
            text("INSERT INTO profile (date_of_birth) VALUES (:born)"), {"born": "1990-05-17"}
        )
    assert "1990-05-17" not in str(failed.value)
