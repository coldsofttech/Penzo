from __future__ import annotations

import pytest

from penzo.money import Currency, Money, currency_codes


class TestCurrencyText:
    def test_short_and_full_forms(self) -> None:
        assert Currency.GBP.code == "GBP"
        assert Currency.GBP.full_name == "Great British Pound"
        assert Currency("JPY").full_name == "Japanese Yen"

    def test_member_still_equals_its_code(self) -> None:
        assert Currency.GBP == "GBP"

    def test_every_member_has_a_full_name(self) -> None:
        assert [c.value for c in Currency] == currency_codes()
        assert all(c.full_name for c in Currency)

    def test_every_member_has_a_symbol(self) -> None:
        assert all(c.symbol for c in Currency)
        assert (Currency.GBP.symbol, Currency.INR.symbol, Currency.XAU.symbol) == ("£", "₹", "XAU")

    def test_separators(self) -> None:
        assert (Currency.GBP.decimal_separator, Currency.GBP.thousands_separator) == (".", ",")
        assert (Currency.EUR.decimal_separator, Currency.EUR.thousands_separator) == (",", ".")


@pytest.mark.parametrize(
    ("minor_units", "currency", "expected"),
    [
        (0, "GBP", "£0.00"),
        (99999, "GBP", "£999.99"),
        (100000, "GBP", "£1,000.00"),
        (-125000000, "EUR", "-€1.250.000,00"),
        (1234567, "JPY", "¥1,234,567"),
        (99999, "INR", "₹999.99"),
        (12000000, "INR", "₹1,20,000.00"),
        (-1234567890, "INR", "-₹1,23,45,678.90"),
        (123456, "CHF", "CHF 1'234.56"),
        (-5, "BHD", "-BD 0.005"),
    ],
)
def test_format(minor_units: int, currency: str, expected: str) -> None:
    assert Money(minor_units, currency).format() == expected
