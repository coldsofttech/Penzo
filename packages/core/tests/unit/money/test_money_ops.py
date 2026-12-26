from __future__ import annotations

import pytest

from penzo import Money, MoneyError


class TestMoney:
    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), Money(150, "USD")),
            (Money(100, "JPY"), Money(50, "JPY"), Money(150, "JPY")),
            (Money(1000, "KWD"), Money(500, "KWD"), Money(1500, "KWD")),
        ],
    )
    def test_add(self, a: Money, b: Money, expected: Money) -> None:
        assert a + b == expected

    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), Money(50, "USD")),
            (Money(100, "JPY"), Money(50, "JPY"), Money(50, "JPY")),
            (Money(1000, "KWD"), Money(500, "KWD"), Money(500, "KWD")),
        ],
    )
    def test_sub(self, a: Money, b: Money, expected: Money) -> None:
        assert a - b == expected

    def test_neg(self) -> None:
        money = Money(1234, "USD")
        assert -money == Money(-1234, "USD")

    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), False),
            (Money(100, "USD"), Money(100, "USD"), False),
            (Money(100, "USD"), Money(150, "USD"), True),
        ],
    )
    def test_less_than(self, a: Money, b: Money, expected: bool) -> None:
        assert (a < b) == expected

    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), False),
            (Money(100, "USD"), Money(100, "USD"), True),
            (Money(100, "USD"), Money(150, "USD"), True),
        ],
    )
    def test_less_equal(self, a: Money, b: Money, expected: bool) -> None:
        assert (a <= b) == expected

    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), True),
            (Money(100, "USD"), Money(100, "USD"), False),
            (Money(100, "USD"), Money(150, "USD"), False),
        ],
    )
    def test_greater_than(self, a: Money, b: Money, expected: bool) -> None:
        assert (a > b) == expected

    @pytest.mark.parametrize(
        ("a", "b", "expected"),
        [
            (Money(100, "USD"), Money(50, "USD"), True),
            (Money(100, "USD"), Money(100, "USD"), True),
            (Money(100, "USD"), Money(150, "USD"), False),
        ],
    )
    def test_greater_equal(self, a: Money, b: Money, expected: bool) -> None:
        assert (a >= b) == expected

    def test_add_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            Money(100, "USD") + Money(50, "EUR")

    def test_sub_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            Money(100, "USD") - Money(50, "EUR")

    def test_less_than_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            _ = Money(100, "USD") < Money(50, "EUR")

    def test_greater_than_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            _ = Money(100, "USD") > Money(50, "EUR")

    def test_less_equal_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            _ = Money(100, "USD") <= Money(50, "EUR")

    def test_greater_equal_different_currencies(self) -> None:
        with pytest.raises(MoneyError):
            _ = Money(100, "USD") >= Money(50, "EUR")

    def test_add_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") + 50

    def test_sub_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") - 50

    def test_less_than_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") < 50

    def test_greater_than_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") > 50

    def test_less_equal_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") <= 50

    def test_greater_equal_invalid_type(self) -> None:
        with pytest.raises(TypeError):
            _ = Money(100, "USD") >= 50

    def test_neg_zero(self) -> None:
        money = Money(0, "USD")
        assert -money == Money(0, "USD")

    def test_comparison_with_non_money(self) -> None:
        money = Money(1234, "USD")
        with pytest.raises(TypeError):
            _ = money < 5000
        with pytest.raises(TypeError):
            _ = money > 5000
        with pytest.raises(TypeError):
            _ = money <= 5000
        with pytest.raises(TypeError):
            _ = money >= 5000

    def test_add_subtract_zero(self) -> None:
        money = Money(1234, "USD")
        assert money + Money(0, "USD") == money
        assert money - Money(0, "USD") == money
