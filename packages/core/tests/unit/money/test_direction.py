from __future__ import annotations

import pytest
from hypothesis import given
from hypothesis import strategies as st

from penzo.money import Direction, Money, MoneyError, direction_of, inflow, outflow, to_account_sign


@given(m=st.builds(Money, minor_units=st.integers(-(10**12), 10**12), currency=st.just("USD")))
def test_outflow_property(m: Money) -> None:
    if m.minor_units >= 0:
        result = outflow(m)
        assert result.minor_units <= 0
        assert direction_of(result) in (Direction.OUT, Direction.NONE)


@given(m=st.builds(Money, minor_units=st.integers(-(10**12), 10**12), currency=st.just("USD")))
def test_inflow_property(m: Money) -> None:
    if m.minor_units >= 0:
        result = inflow(m)
        assert result.minor_units >= 0
        assert direction_of(result) in (Direction.IN, Direction.NONE)


@given(m=st.builds(Money, minor_units=st.integers(-(10**12), 10**12), currency=st.just("USD")))
def test_to_account_sign_property(m: Money) -> None:
    result = to_account_sign(to_account_sign(m, inverted=True), inverted=True)
    assert result == m
    assert to_account_sign(m, inverted=False) == m


def test_zero_money() -> None:
    zero = Money(0, "USD")
    assert direction_of(zero) == Direction.NONE
    assert outflow(zero) == zero
    assert inflow(zero) == zero


def test_outflow_inflow_negative_raises() -> None:
    negative = Money(-1, "USD")
    with pytest.raises(MoneyError):
        outflow(negative)
    with pytest.raises(MoneyError):
        inflow(negative)


def test_direction_of_positive_negative() -> None:
    positive = Money(1, "USD")
    negative = Money(-1, "USD")
    assert direction_of(positive) == Direction.IN
    assert direction_of(negative) == Direction.OUT


def test_currency_preserved() -> None:
    m = Money(123, "EUR")
    assert outflow(m).currency == "EUR"
    assert inflow(m).currency == "EUR"
    assert to_account_sign(m, inverted=True).currency == "EUR"
