"""Properties that hold for any amount of money."""

from __future__ import annotations

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from penzo.money import Money, MoneyError

# One currency for each number of decimal places: none, two and three.
_CURRENCIES = st.sampled_from(["JPY", "GBP", "KWD"])
_MINOR = st.integers(-(10**18), 10**18)


@given(minor=_MINOR, currency=_CURRENCIES)
def test_text_reads_back_as_the_same_amount(minor: int, currency: str) -> None:
    money = Money(minor, currency)

    assert Money.from_string(money.to_string(), currency) == money


@given(left=_MINOR, right=_MINOR, currency=_CURRENCIES)
def test_subtracting_what_was_added_returns_the_start(left: int, right: int, currency: str) -> None:
    start, other = Money(left, currency), Money(right, currency)

    assert (start + other) - other == start
    assert start + other == other + start


@given(left=_MINOR, right=_MINOR, first=_CURRENCIES, second=_CURRENCIES)
def test_currencies_are_never_mixed(left: int, right: int, first: str, second: str) -> None:
    assume(first != second)

    with pytest.raises(MoneyError):
        Money(left, first) + Money(right, second)
    with pytest.raises(MoneyError):
        Money(left, first) - Money(right, second)
