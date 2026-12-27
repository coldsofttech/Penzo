"""The plan's limit on a family's own merchants."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.categories import CategoryLimitError

if TYPE_CHECKING:
    from penzo.family._session import FamilySession


def test_free_allows_five_merchants_of_its_own(session: FamilySession) -> None:
    category = next(each for each in session.categories.list() if each.parent_id)
    assert session.merchants.custom_limit() == 5
    for number in range(5):
        session.merchants.create(f"Corner stall {number}", category.id)
    with pytest.raises(CategoryLimitError, match="5 merchants of your own"):
        session.merchants.create("One too many", category.id)
    assert sum(not each.system for each in session.merchants.list()) == 5
