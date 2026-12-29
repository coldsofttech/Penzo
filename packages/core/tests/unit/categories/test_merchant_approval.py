"""A member's merchant waits for the admin."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.categories import CategoryError

if TYPE_CHECKING:
    import penzo
    from penzo.family._session import FamilySession


def test_a_members_merchant_waits_for_the_admin(c: penzo.Client, session: FamilySession) -> None:
    category = next(each for each in session.categories.list() if each.parent_id)
    sam = session.profiles.create("Sam", "adult", date_of_birth=date(1992, 1, 1))
    temporary = session.profiles.reset_password(sam.id)
    with c.family.login("Smith", temporary, sam.id) as member:
        member.change_password(temporary, "another-password-12")
        made = member.merchants.create("Corner stall", category.id)
        assert not made.shared

    assert made.id not in [each.id for each in session.merchants.list()]
    assert [item.name for item in session.merchants.pending()] == ["Corner stall"]
    assert "Corner stall is waiting for approval" in str(session.notifications.list())
    session.merchants.approve(made.id)
    assert made.id in [each.id for each in session.merchants.list()]
    assert session.merchants.pending() == []


def test_each_needs_its_own_approval(c: penzo.Client, session: FamilySession) -> None:
    sam = session.profiles.create("Sam", "adult", date_of_birth=date(1992, 1, 1))
    temporary = session.profiles.reset_password(sam.id)
    with c.family.login("Smith", temporary, sam.id) as member:
        member.change_password(temporary, "another-password-12")
        parent = member.categories.create("Boats")
        child = member.categories.create("Moorings", parent_id=parent.id)
        made = member.merchants.create("Corner stall", child.id)

    with pytest.raises(CategoryError, match='Approve the subcategory "Moorings" first'):
        session.merchants.approve(made.id)
    with pytest.raises(CategoryError, match='Approve the category "Boats" first'):
        session.categories.approve(child.id)
    waiting = {item.name: item.subcategory for item in session.categories.pending()}
    assert waiting == {"Boats": False, "Moorings": True}

    session.categories.approve(parent.id)
    session.categories.approve(child.id)
    session.merchants.approve(made.id)
    assert session.merchants.pending() == []
