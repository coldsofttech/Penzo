from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.categories import CategoryError
from penzo.merchants import MerchantType

if TYPE_CHECKING:
    from penzo.families import FamilySession


def _groceries(session: FamilySession) -> str:
    return next(each.id for each in session.categories.list() if each.name == "Groceries")


def test_type_is_optional_and_can_be_cleared(session: FamilySession) -> None:
    merchant = session.merchants.create("Hill Farm", _groceries(session))
    assert merchant.type is None
    changed = session.merchants.update(merchant.id, type="shop")
    assert changed.type is MerchantType.SHOP
    assert session.merchants.update(merchant.id, name="Hill").type is MerchantType.SHOP
    assert session.merchants.update(merchant.id, type=None).type is None


def test_unknown_type_is_refused(session: FamilySession) -> None:
    with pytest.raises(CategoryError, match="Merchant type"):
        session.merchants.create("Hill Farm", _groceries(session), type="castle")


def test_categorising_returns_the_type(session: FamilySession) -> None:
    session.merchants.create("Hill Farm", _groceries(session), type=MerchantType.PERSON)
    own = session.category_rules.categorise("PAYMENT TO HILL FARM")
    assert own.merchant_type == "person"
    assert session.category_rules.categorise("TESCO STORES 1234").merchant_type == "shop"
    assert session.category_rules.categorise("SOMETHING ELSE").merchant_type is None


def test_every_bundled_merchant_has_a_known_type_and_category() -> None:
    from penzo._config import _CATEGORIES_FILE, _MERCHANTS_FILE, _load_array

    keys = {
        f"{category['key']}.{sub['key']}"
        for category in _load_array(_CATEGORIES_FILE, "category")
        for sub in category.get("subcategories", [])
    }
    for merchant in _load_array(_MERCHANTS_FILE, "merchant"):
        assert MerchantType(merchant["type"])
        assert merchant["category"] in keys, merchant["name"]
