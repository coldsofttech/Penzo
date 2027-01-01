"""Which year a date gets when the statement writes it without one."""

from __future__ import annotations

from datetime import date

import pytest

from penzo.importers import YearRequiredError
from penzo.importers._pdf._years import _add_years, _latest_date


@pytest.mark.parametrize(
    "written",
    [
        "05/04/2024",
        "05-04-2024",
        "05.04.2024",
        "05/04/24",
        "05-Apr-2024",
        "05-Apr-24",
        "5 Apr 24",
        "5 April 2024",
        "April 5, 2024",
        "2024-04-05",
    ],
)
def test_reads_a_full_date(written: str) -> None:
    assert _latest_date(f"Statement date {written}.", month_first=False) == date(2024, 4, 5)


def test_reads_sept() -> None:
    assert _latest_date("To 5 Sept 2024", month_first=False) == date(2024, 9, 5)


@pytest.mark.parametrize("written", ["12 Jan 45.00", "version 1.2.3", "Ref 12-34-56-78"])
def test_an_amount_or_number_is_not_a_date(written: str) -> None:
    assert _latest_date(written, month_first=False) is None


@pytest.mark.parametrize(
    ("text", "year", "expected"),
    [
        ("Statement date 30-09-2024", None, "2024-09-12"),
        ("Statement date 30-09-2024", 2020, "2024-09-12"),
        ("", 2020, "2020-09-12"),
    ],
)
def test_the_file_is_trusted_before_the_given_year(
    text: str, year: int | None, expected: str
) -> None:
    rows = [["12 Sept"]]

    _add_years(["Date"], rows, text, False, year)

    assert rows == [[expected]]


def test_a_given_year_covers_new_year() -> None:
    rows = [["30 Dec"], ["2 Jan"]]

    _add_years(["Date"], rows, "", False, 2026)

    assert rows == [["2025-12-30"], ["2026-01-02"]]


def test_a_year_is_asked_for_when_nothing_gives_one() -> None:
    with pytest.raises(YearRequiredError):
        _add_years(["Date"], [["12 Jan"]], "", False, None)


def test_dates_with_a_year_need_none() -> None:
    rows = [["12 Jan 2024"]]

    _add_years(["Date"], rows, "", False, None)

    assert rows == [["12 Jan 2024"]]
