from __future__ import annotations

import pytest

from penzo import Money, MoneyError


def test_unknown_currency_keeps_its_code() -> None:
    with pytest.raises(MoneyError) as error:
        Money(1, "XYZ")
    assert error.value.codes == ["XYZ"]


def test_bool_amount_is_rejected() -> None:
    with pytest.raises(MoneyError):
        Money(True, "GBP")


def test_very_long_amounts_raise_money_error() -> None:
    with pytest.raises(MoneyError):
        Money.from_string("1" * 5000, "GBP")
    with pytest.raises(MoneyError):
        Money(10**5000, "GBP").to_string()
