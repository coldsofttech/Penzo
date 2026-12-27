"""The region of a merchant."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.categories import CategoryError
from penzo.merchants import Merchant, MerchantRegion

if TYPE_CHECKING:
    from penzo.family._session import FamilySession


def test_shipped_merchants_have_their_region(session: FamilySession) -> None:
    listed = {each.name: each.region for each in session.merchants.list()}

    assert Merchant.TESCO.region is MerchantRegion.UK
    assert listed[Merchant.TESCO] is MerchantRegion.UK
    assert listed[Merchant.UBER] is MerchantRegion.GLOBAL


def test_a_merchant_of_your_own_may_have_a_region(session: FamilySession) -> None:
    category = next(each for each in session.categories.list() if each.parent_id)
    merchant = session.merchants.create("Corner stall", category.id)
    assert merchant.region is None

    changed = session.merchants.update(merchant.id, region="india")
    assert changed.region is MerchantRegion.INDIA
    assert session.merchants.update(merchant.id, region=None).region is None
    with pytest.raises(CategoryError, match="Region must be one of"):
        session.merchants.update(merchant.id, region="mars")
