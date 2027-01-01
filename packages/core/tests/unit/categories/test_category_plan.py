from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from penzo.categories import CategoryLimitError

if TYPE_CHECKING:
    from penzo.families import FamilySession

_PRO = [
    {
        "key": "eating_out",
        "name": "Eating out",
        "type": "spend",
        "subcategories": [{"key": "restaurants", "name": "Restaurants"}],
    },
    {
        "key": "income",
        "name": "Income",
        "type": "income",
        "subcategories": [{"key": "bonus", "name": "Bonus"}],
    },
]
_MERCHANT = {"name": "Nandos", "match": ["nandos"], "category": "eating_out.restaurants"}


class _AddOn:
    def __init__(self, licensed: bool) -> None:
        self.licensed = licensed

    def family_limit(self) -> int | None:
        return 1

    def category_limit(self, source: str) -> int | None:
        return None if self.licensed else 5

    def categories(self) -> list[dict[str, Any]]:
        return [entry | {"available": self.licensed} for entry in _PRO]

    def merchants(self) -> list[dict[str, Any]]:
        return [_MERCHANT] if self.licensed else []

    def learns_categories(self) -> bool:
        return self.licensed


def _install(session: FamilySession, licensed: bool) -> None:
    session._families._addons = [_AddOn(licensed)]  # type: ignore[list-item]


def _ids(session: FamilySession) -> dict[str, str]:
    return {each.name: each.id for each in session.categories.list()}


def test_pro_categories_appear_only_with_a_licence(session: FamilySession) -> None:
    _install(session, False)
    assert not {"Eating out", "Bonus"} & set(_ids(session))

    _install(session, True)
    assert {"Eating out", "Restaurants", "Bonus"} <= set(_ids(session))
    found = session.category_rules.categorise("NANDOS LEEDS")
    assert found.category_id == _ids(session)["Restaurants"]
    assert len(_ids(session)) == len(session.categories.list())


def test_a_lapsed_licence_keeps_only_what_is_in_use(session: FamilySession) -> None:
    _install(session, True)
    restaurants = _ids(session)["Restaurants"]
    rule = session.category_rules.create(restaurants, text="curry")
    _install(session, False)

    listed = set(_ids(session))
    assert {"Eating out", "Restaurants"} <= listed
    assert "Bonus" not in listed
    assert [each.id for each in session.category_rules.list()] == [rule.id]
    assert session.category_rules.categorise("CURRY").reason == "No rule matched"
    with pytest.raises(CategoryLimitError):
        session.category_rules.update(rule.id, restaurants, text="curry house")
    with pytest.raises(CategoryLimitError):
        session.category_rules.create(restaurants, text="pizza")


def test_free_allows_five_of_your_own_and_five_in_each(session: FamilySession) -> None:
    session._families._addons = []
    categories = session.categories
    mine = [categories.create(f"Mine {number}") for number in range(5)]
    with pytest.raises(CategoryLimitError):
        categories.create("Sixth")

    for number in range(5):
        categories.create(f"Part {number}", parent_id=mine[0].id)
    with pytest.raises(CategoryLimitError):
        categories.create("Part 6", parent_id=mine[0].id)
    with pytest.raises(CategoryLimitError):
        categories.create("Extra", parent_id=_ids(session)["Housing"])

    _install(session, True)
    categories.create("Sixth")
    categories.create("Part 6", parent_id=mine[0].id)


class _IconAddOn:
    def __init__(self, licensed: bool) -> None:
        self.licensed = licensed

    def premium_designs(self, kind: str) -> bool:
        return self.licensed

    def icons(self) -> list[dict[str, Any]]:
        return [{"name": "tsunami", "categories": ["Weather"], "tags": ["wave"]}]


def test_pro_icons_lock_without_a_licence_and_stay_once_chosen(session: FamilySession) -> None:
    categories = session.categories
    session._families._addons = [_IconAddOn(False)]  # type: ignore[list-item]
    assert "tsunami" in {icon.name for icon in categories.icons()}
    assert categories.locked_icons() == {"tsunami"}
    with pytest.raises(CategoryLimitError):
        categories.create("Surfing", icon="tsunami")

    session._families._addons = [_IconAddOn(True)]  # type: ignore[list-item]
    made = categories.create("Surfing", icon="tsunami")

    session._families._addons = []
    assert categories.rename(made.id, "Waves", icon="tsunami").icon == "tsunami"


def test_a_category_another_request_has_just_added_is_skipped(session: FamilySession) -> None:
    # A second copy of each row stands in for a request that read before the first one saved.
    session._families._addons = [_AddOn(True), _AddOn(True)]  # type: ignore[list-item]

    names = [each.name for each in session.categories.list()]

    assert names.count("Eating out") == names.count("Restaurants") == 1
