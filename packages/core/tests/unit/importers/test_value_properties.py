"""Properties of reading dates, amounts and their signs from a statement's text."""

from __future__ import annotations

from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st

from penzo._config import _IMPORTERS_FILE, _load_table
from penzo.importers._rows._values import _amount, _date, _date_format

_DATES = _load_table(_IMPORTERS_FILE, "dates")
_FORMATS = [
    (written, month_first)
    for order, month_first in (("day_first", False), ("month_first", True), ("unambiguous", False))
    for written in _DATES[order]
]
# A two-digit year is read as 1969 to 2068.
_DAYS = st.dates(date(1969, 1, 1), date(2068, 12, 31))
_MINOR = st.integers(1, 10**15)
_NEGATIVE = ["({})", "-{}", "{}-", "\u2212{}", "{} DR", "{}D", "£{} DR"]
_POSITIVE = ["{}", "£{}", "{} CR", "{}C", "GBP {}"]


def _written(minor: int, decimal: str) -> str:
    """Return minor units as a statement prints them, with thousands separators."""
    text = f"{minor // 100:,}.{minor % 100:02}"
    return text if decimal == "." else text.translate(str.maketrans(",.", ".,"))


@pytest.mark.parametrize(("written", "month_first"), _FORMATS)
@given(days=st.lists(_DAYS, min_size=1, max_size=30))
def test_dates_read_back_as_written(written: str, month_first: bool, days: list[date]) -> None:
    texts = [day.strftime(written) for day in days]

    found = _date_format(texts, month_first)

    assert found is not None
    assert [_date(text, found) for text in texts] == days


@given(
    parts=st.lists(st.tuples(st.integers(1, 12), st.integers(1, 12)), min_size=1, max_size=30),
    month_first=st.booleans(),
)
def test_the_country_decides_an_ambiguous_order(
    parts: list[tuple[int, int]], month_first: bool
) -> None:
    texts = [f"{first:02}/{second:02}/2025" for first, second in parts]

    assert _date_format(texts, month_first) == ("%m/%d/%Y" if month_first else "%d/%m/%Y")


@given(minor=_MINOR, decimal=st.sampled_from(".,"), shape=st.sampled_from(_NEGATIVE))
def test_money_out_is_negative(minor: int, decimal: str, shape: str) -> None:
    assert _amount(shape.format(_written(minor, decimal)), decimal, "GBP") == -minor


@given(minor=_MINOR, decimal=st.sampled_from(".,"), shape=st.sampled_from(_POSITIVE))
def test_money_in_is_positive(minor: int, decimal: str, shape: str) -> None:
    assert _amount(shape.format(_written(minor, decimal)), decimal, "GBP") == minor


@given(text=st.text(), decimal=st.sampled_from(".,"))
def test_any_text_is_read_or_refused(text: str, decimal: str) -> None:
    result = _amount(text, decimal, "GBP")

    assert result is None or abs(result) <= 10**15
