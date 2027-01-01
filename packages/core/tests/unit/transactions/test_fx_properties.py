"""Properties of converting a transfer at an exchange rate."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace

from hypothesis import given
from hypothesis import strategies as st

from penzo.transactions._transfers._fx import _converted, _other_size, _Terms

# Decimal places of each currency.
_PLACES = {"JPY": 0, "GBP": 2, "KWD": 3}
_CURRENCIES = st.sampled_from(sorted(_PLACES))
_SIZES = st.integers(1, 10**9)
_RATES = st.decimals(Decimal("0.0001"), Decimal("10000"), places=4)


def _row(amount_minor: int, currency: str) -> SimpleNamespace:
    return SimpleNamespace(amount_minor=amount_minor, currency=currency)


@given(size=_SIZES, fee=st.integers(0, 10**4), rate=_RATES, own=_CURRENCIES, other=_CURRENCIES,
       sending=st.booleans())  # fmt: skip
def test_result_is_the_exact_value_rounded_half_up(
    size: int, fee: int, rate: Decimal, own: str, other: str, sending: bool
) -> None:
    fee = min(fee, size)
    scale = Fraction(10) ** (_PLACES[other] - _PLACES[own])
    if sending:
        exact = (size - fee) * Fraction(rate) * scale
    else:
        exact = size / Fraction(rate) * scale + fee

    result = _converted(_row(-size if sending else size, own), other, str(rate), fee)

    assert -Fraction(1, 2) < result - exact <= Fraction(1, 2)


@given(half=st.integers(0, 10**9), currency=_CURRENCIES)
def test_an_exact_half_rounds_up(half: int, currency: str) -> None:
    assert _converted(_row(-(2 * half + 1), currency), currency, "0.5", 0) == half + 1


@given(size=_SIZES, sending=st.booleans())
def test_other_side_is_signed_the_opposite_way(size: int, sending: bool) -> None:
    terms = _Terms(rate="1.25")
    amount = -size if sending else size

    other = _other_size(_row(amount, "GBP"), "KWD", terms)

    assert (other > 0) is sending
