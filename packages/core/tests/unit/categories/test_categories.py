from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.categories import (
    CategoryError,
    CategoryLimitError,
    CategoryNotFoundError,
    DuplicateCategoryError,
)
from penzo.families import NotAllowedError
from penzo.icons import list_icons, search_icons

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def _find(session: FamilySession, name: str) -> str:
    return next(each.id for each in session.categories.list() if each.name == name)


def test_defaults_are_seeded(session: FamilySession) -> None:
    found = session.categories.list()
    top = [each.name for each in found if each.parent_id is None]
    assert top[0] == "Income"
    assert top[-1] == "Other"
    assert len(top) == 8
    assert "Supermarket" in [each.name for each in found]
    assert all(each.shared for each in found)


def test_add_rename_and_remove(session: FamilySession) -> None:
    categories = session.categories
    made = categories.create("Boats")
    child = categories.create("Mooring", parent_id=made.id)
    with pytest.raises(DuplicateCategoryError):
        categories.create("boats")
    with pytest.raises(CategoryError):
        categories.create("Deeper", parent_id=child.id)
    assert categories.rename(made.id, "Sailing").name == "Sailing"
    categories.delete(made.id)
    with pytest.raises(CategoryNotFoundError):
        categories.rename(child.id, "Berth")


def test_removal_moves_to_the_destination(session: FamilySession) -> None:
    categories = session.categories
    boats, sailing = categories.create("Boats"), categories.create("Sailing")
    child = categories.create("Mooring", parent_id=boats.id)
    shop = session.merchants.create("Marina", child.id)

    def chosen() -> str | None:
        return next(each.category_id for each in session.merchants.list() if each.id == shop.id)

    categories.delete(child.id)
    assert chosen() == boats.id
    with pytest.raises(CategoryError):
        categories.delete(boats.id, into=boats.id)
    categories.delete(boats.id, into=sailing.id)
    assert chosen() == sailing.id


def test_icons(session: FamilySession) -> None:
    categories = session.categories
    assert next(c for c in categories.list() if c.name == "Cash").icon == "cash"
    made = categories.create("Sailing", icon="gift")
    assert categories.rename(made.id, "Boats").icon == "gift"
    assert categories.rename(made.id, "Boats", icon="airplane").icon == "airplane"
    with pytest.raises(CategoryError):
        categories.create("Skiing", icon="no-such-icon")
    with pytest.raises(CategoryError):
        categories.create("Skiing", icon="tsunami")
    assert len(list_icons()) == 41
    assert categories.icons() == list_icons()
    assert "basket" in [icon.name for icon in search_icons("shopping bask")]


def test_shipped_categories_stay(session: FamilySession) -> None:
    locked = ("Cash", "Cash withdrawals", "Transfers", "Between my accounts", "Card payments")
    for name in (*locked, "Other", "Uncategorised", "Groceries", "Supermarket"):
        with pytest.raises(CategoryError):
            session.categories.delete(_find(session, name))
        with pytest.raises(CategoryError):
            session.categories.rename(_find(session, name), "Renamed")


def test_categorise_in_order(session: FamilySession) -> None:
    rules = session.category_rules
    shipped = rules.categorise("CARD PAYMENT TO TESCO STORES 1234")
    assert (shipped.merchant, shipped.category_id) == ("Tesco", _find(session, "Supermarket"))
    assert shipped.reason == "Penzo's rule for Tesco"

    session.merchants.create("Corner Shop", _find(session, "Convenience"))
    own = rules.categorise("CORNER SHOP LEEDS")
    assert (own.merchant, own.category_id) == ("Corner Shop", _find(session, "Convenience"))

    with pytest.raises(CategoryLimitError):
        rules.create(_find(session, "Beverages"), merchant="Tesco")

    unknown = rules.categorise("POS 99812 ZZ WIDGETS")
    assert (unknown.merchant, unknown.reason) == ("Zz Widgets", "No rule matched")
    assert unknown.category_id == _find(session, "Uncategorised")


def test_member_additions_wait_for_the_admin(c: penzo.Client, session: FamilySession) -> None:
    sam = session.profiles.create("Sam", "adult", date_of_birth=date(1992, 1, 1))
    temporary = session.profiles.reset_password(sam.id)
    with c.families.login("Smith", temporary, sam.id) as member:
        member.change_password(temporary, "another-password-12")
        made = member.categories.create("Boats")
        assert not made.shared
        with pytest.raises(NotAllowedError):
            member.categories.pending()
        with pytest.raises(NotAllowedError):
            member.categories.delete(_find(member, "Groceries"))

    assert made.id not in [each.id for each in session.categories.list()]
    assert [item.name for item in session.categories.pending()] == ["Boats"]
    assert "Boats is waiting for approval" in str(session.notifications.list())
    session.categories.approve(made.id)
    assert made.id in [each.id for each in session.categories.list()]
    assert session.categories.pending() == []
