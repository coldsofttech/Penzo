from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from penzo.families import FamilySession


def _day(session: FamilySession) -> int:
    # Read through a call, so mypy does not narrow it between changes.
    return session.month_start_day


def test_months_start_on_the_1st_until_chosen(session: FamilySession) -> None:
    assert _day(session) == 1

    session.set_month_start_day(25)

    assert _day(session) == 25


@pytest.mark.parametrize("day", [0, 29, -1])
def test_a_day_some_months_lack_is_refused(session: FamilySession, day: int) -> None:
    with pytest.raises(ValueError, match="1 to 28"):
        session.set_month_start_day(day)

    assert _day(session) == 1


def test_weeks_start_on_monday_until_chosen(session: FamilySession) -> None:
    assert session.week_start_day == 0

    session.set_week_start_day(6)

    assert session.week_start_day == 6
    with pytest.raises(ValueError, match="0 "):
        session.set_week_start_day(7)
