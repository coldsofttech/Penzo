"""Tests for the ``Merchant`` enum."""

from __future__ import annotations

from penzo._config import _MERCHANTS_FILE, _load_array
from penzo.merchants import Merchant, MerchantType


def test_every_shipped_merchant_is_a_member() -> None:
    assert len(Merchant) == len(_load_array(_MERCHANTS_FILE, "merchant"))


def test_member_has_its_name_type_and_category() -> None:
    assert Merchant.TESCO.value == "Tesco"
    assert Merchant.TESCO.type is MerchantType.SHOP
    assert Merchant.TESCO.category == "groceries.supermarket"
    assert Merchant.NATIONAL_RAIL.value == "National Rail"
    assert Merchant.SAINSBURYS.full_name == "Sainsbury's"
