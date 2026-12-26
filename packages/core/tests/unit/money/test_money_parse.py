from __future__ import annotations

import pytest

from penzo import Money, MoneyError


class TestMoney:
    def test_init_valid(self) -> None:
        money = Money(1234, "USD")
        assert money.minor_units == 1234
        assert money.currency == "USD"

    def test_init_invalid_minor_units(self) -> None:
        with pytest.raises(MoneyError, match="minor_units must be an integer"):
            Money("1234", "USD")  # type: ignore[arg-type]

    def test_init_invalid_currency(self) -> None:
        with pytest.raises(MoneyError):
            Money(1234, "XYZ")

    @pytest.mark.parametrize(
        ("amount", "currency", "expected_minor_units"),
        [
            ("12.34", "USD", 1234),
            ("0.01", "USD", 1),
            ("1000.00", "USD", 100000),
            ("0.00", "USD", 0),
            ("1234", "JPY", 1234),
            ("1234.567", "KWD", 1234567),
        ],
    )
    def test_from_string(self, amount: str, currency: str, expected_minor_units: int) -> None:
        money = Money.from_string(amount, currency)
        assert money.minor_units == expected_minor_units
        assert money.currency == currency

    @pytest.mark.parametrize(
        ("amount", "currency"),
        [
            ("12.345", "USD"),  # too many fractional digits
            ("12.34e5", "USD"),  # exponent notation
            ("12 34", "USD"),  # spaces
            ("abc", "USD"),  # non-numeric
        ],
    )
    def test_from_string_invalid(self, amount: str, currency: str) -> None:
        with pytest.raises(MoneyError):
            Money.from_string(amount, currency)

    @pytest.mark.parametrize(
        ("currency", "expected_exp"),
        [("USD", 2), ("JPY", 0), ("KWD", 3)],
    )
    def test_exponent(self, currency: str, expected_exp: int) -> None:
        money = Money(1234, currency)
        assert money.exponent == expected_exp

    def test_negative_amount_string(self) -> None:
        money = Money.from_string("-12.34", "USD")
        assert money.minor_units == -1234
        assert money.to_string() == "-12.34"

    def test_zero_amount_string(self) -> None:
        money = Money.from_string("0.00", "USD")
        assert money.minor_units == 0
        assert money.to_string() == "0.00"
        money = Money.from_string("0", "JPY")
        assert money.minor_units == 0
        assert money.to_string() == "0"

    def test_amount_with_leading_zeros(self) -> None:
        money = Money.from_string("0012.34", "USD")
        assert money.minor_units == 1234
        assert money.to_string() == "12.34"
        money = Money.from_string("0000", "JPY")
        assert money.minor_units == 0
        assert money.to_string() == "0"

    def test_from_string_with_exponent(self) -> None:
        money = Money.from_string("1234.567", "KWD")
        assert money.minor_units == 1234567
        assert money.to_string() == "1234.567"
        money = Money.from_string("1234", "JPY")
        assert money.minor_units == 1234
        assert money.to_string() == "1234"

    def test_from_string_negative(self) -> None:
        money = Money.from_string("-1234", "JPY")
        assert money.minor_units == -1234
        assert money.to_string() == "-1234"
        money = Money.from_string("-1234.567", "KWD")
        assert money.minor_units == -1234567
        assert money.to_string() == "-1234.567"

    def test_from_string_edge_cases(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string("1e5", "USD")
        with pytest.raises(MoneyError):
            Money.from_string(" 123 ", "USD")
        with pytest.raises(MoneyError):
            Money.from_string("12.34.56", "USD")
        with pytest.raises(MoneyError):
            Money.from_string("", "USD")

    def test_currency_code_validation(self) -> None:
        with pytest.raises(MoneyError):
            Money(1234, "INVALID")
        with pytest.raises(MoneyError):
            Money(1234, "")
        with pytest.raises(MoneyError):
            Money(1234, "US")

    def test_money_class_is_frozen(self) -> None:
        money = Money(1234, "USD")
        with pytest.raises(AttributeError):
            money.minor_units = 5678  # type: ignore[misc]

    def test_from_string_exact_decimal_places(self) -> None:
        money = Money.from_string("12.34", "USD")
        assert money.minor_units == 1234
        assert money.to_string() == "12.34"
        money = Money.from_string("12.345", "KWD")
        assert money.minor_units == 12345
        assert money.to_string() == "12.345"

    def test_from_string_rounding(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string("12.3456", "USD")
        with pytest.raises(MoneyError):
            Money.from_string("12.3456789", "KWD")

    def test_zero_exponent_currency(self) -> None:
        money = Money.from_string("1234", "JPY")
        assert money.minor_units == 1234
        assert money.to_string() == "1234"

    def test_large_numbers(self) -> None:
        money = Money.from_string("999999999999.99", "USD")
        assert money.minor_units == 99999999999999
        assert money.to_string() == "999999999999.99"

    def test_small_numbers(self) -> None:
        money = Money.from_string("0.01", "USD")
        assert money.minor_units == 1
        assert money.to_string() == "0.01"
        money = Money.from_string("0.001", "KWD")
        assert money.minor_units == 1
        assert money.to_string() == "0.001"

    def test_zero_amount_with_negative_sign(self) -> None:
        money = Money.from_string("-0.00", "USD")
        assert money.minor_units == 0
        assert money.to_string() == "0.00"
        money = Money.from_string("-0", "JPY")
        assert money.minor_units == 0
        assert money.to_string() == "0"

    def test_from_string_invalid_currency_code(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string("1234", "XYZ")

    def test_from_string_empty_amount(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string("", "USD")

    def test_from_string_non_string_amount(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string(1234, "USD")  # type: ignore[arg-type]

    def test_from_string_non_string_currency(self) -> None:
        with pytest.raises(MoneyError):
            Money.from_string("1234", 1234)  # type: ignore[arg-type]
