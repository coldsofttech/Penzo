from __future__ import annotations

import pytest

from penzo import Money


class TestMoney:
    @pytest.mark.parametrize(
        ("minor_units", "currency", "expected"),
        [
            (1234, "USD", "12.34"),
            (1234, "JPY", "1234"),
            (1234567, "KWD", "1234.567"),
            (-1234, "USD", "-12.34"),
        ],
    )
    def test_to_string(self, minor_units: int, currency: str, expected: str) -> None:
        money = Money(minor_units, currency)
        assert money.to_string() == expected

    @pytest.mark.parametrize(
        ("amount", "currency"),
        [
            ("12.34", "USD"),
            ("1234", "JPY"),
            ("1234.567", "KWD"),
        ],
    )
    def test_round_trip(self, amount: str, currency: str) -> None:
        money = Money.from_string(amount, currency)
        assert money.to_string() == amount

    def test_to_string_zero(self) -> None:
        assert Money(0, "USD").to_string() == "0.00"
        assert Money(0, "JPY").to_string() == "0"
        assert Money(0, "KWD").to_string() == "0.000"

    def test_to_string_negative(self) -> None:
        assert Money(-1234, "USD").to_string() == "-12.34"
        assert Money(-1234, "JPY").to_string() == "-1234"
        assert Money(-1234567, "KWD").to_string() == "-1234.567"

    def test_neg_zero_to_string(self) -> None:
        assert Money(-0, "USD").to_string() == "0.00"
        assert Money(-0, "JPY").to_string() == "0"
