"""Actions that add-ons carry out."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.families import NotAllowedError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def test_an_action_needs_an_addon(c: penzo.Client, session: FamilySession) -> None:
    assert c.addon_actions() == []
    with pytest.raises(NotAllowedError):
        c.run_addon_action("categories.bulk-approve", session, {"ids": []})
