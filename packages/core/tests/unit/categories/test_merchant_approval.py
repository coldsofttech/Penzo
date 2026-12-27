"""A member's merchant waits for the admin."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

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
