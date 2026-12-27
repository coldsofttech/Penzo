"""Tests for the shipped merchants a family holds."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.categories._errors import CategoryError
from penzo.merchants import Merchant

if TYPE_CHECKING:
    from penzo.family._session import FamilySession


def test_shipped_merchants_are_listed_once(session: FamilySession) -> None:
    session.merchants.list()
    listed = session.merchants.list()

    assert len(listed) == len(Merchant)
    assert all(each.system for each in listed)


def test_only_the_category_of_a_shipped_merchant_can_change(session: FamilySession) -> None:
    tesco = next(each for each in session.merchants.list() if each.name == Merchant.TESCO)

    convenience = next(each for each in session.categories.list() if each.name == "Convenience")

    session.merchants.update(tesco.id, name=tesco.name, category_id=convenience.id)

    chosen = session.category_rules.categorise("TESCO STORES 1234")
    assert chosen.category_id == convenience.id
    for change in ({"name": "Tesco Express"}, {"type": None}, {"region": "us"}):
        with pytest.raises(CategoryError, match="Only the category"):
            session.merchants.update(tesco.id, **change)
    with pytest.raises(CategoryError):
        session.merchants.delete(tesco.id)


def test_an_addons_merchants_are_listed_with_the_shipped_ones(
    session: FamilySession, monkeypatch: pytest.MonkeyPatch
) -> None:
    entries = [
        {"name": "Hill Fuel", "match": ["hill fuel"], "category": "transport.fuel"},
        {"name": "Later", "match": ["later"], "category": "eating_out.takeaway"},
    ]
    monkeypatch.setattr(
        session.merchants._family._families,
        "_addon_entries",
        lambda method: entries if method == "merchants" else [],
    )

    names = {each.name for each in session.merchants.list()}

    # "Later" waits until its category is there.
    assert "Hill Fuel" in names
    assert "Later" not in names
    assert len(names) == len(Merchant) + 1


def test_an_addon_repeating_a_shipped_merchant_adds_it_once(
    session: FamilySession, monkeypatch: pytest.MonkeyPatch
) -> None:
    entries = [{"name": "Tesco", "match": ["tesco"], "category": "groceries.supermarket"}]
    monkeypatch.setattr(
        session.merchants._family._families,
        "_addon_entries",
        lambda method: entries if method == "merchants" else [],
    )

    assert len(session.merchants.list()) == len(Merchant)
