"""Merchant types an add-on adds."""

from __future__ import annotations

from typing import Any

import pytest

from penzo._engine._clean import _find_bundled
from penzo.categories import CategoryError
from penzo.merchants import MerchantType
from penzo.merchants._fields import _types


class _Families:
    def __init__(self, available: bool) -> None:
        self.available = available

    def _addon_entries(self, method: str) -> list[dict[str, Any]]:
        return [{"key": "government", "name": "Government", "available": self.available}]


class _Family:
    def __init__(self, available: bool) -> None:
        self._families = _Families(available)


def test_added_type_can_be_chosen_with_a_license() -> None:
    family = _Family(True)
    assert _types._type_code("government", family) == "government"
    assert [each.key for each in _types._all_types(family)][-1] == "government"


def test_added_type_needs_a_license() -> None:
    with pytest.raises(CategoryError, match="needs a license"):
        _types._type_code("government", _Family(False))


def test_stored_types() -> None:
    assert _types._stored_type("shop") is MerchantType.SHOP
    assert _types._stored_type("government") == "government"
    assert _types._stored_type(None) is None


def test_an_added_merchant_with_a_longer_match_wins() -> None:
    mobile = {"name": "Tesco Mobile", "match": ["tesco mobile"]}
    assert _find_bundled("TESCO MOBILE 07", [mobile]) == mobile
    shipped = _find_bundled("TESCO STORES 12", [mobile])
    assert shipped is not None
    assert shipped["name"] == "Tesco"


@pytest.mark.parametrize(("given", "shown"), [("bank2", "bank2"), ('x" y', "tag"), (None, "tag")])
def test_an_added_type_icon_is_an_icon_name_or_generic(given: str | None, shown: str) -> None:
    assert _types._icon_name(given) == shown


def test_every_own_type_has_its_own_icon() -> None:
    family = _Family(False)
    icons = [each.icon for each in _types._all_types(family) if each.key != "government"]
    assert "tag" not in icons
    assert len(set(icons)) == len(icons)
