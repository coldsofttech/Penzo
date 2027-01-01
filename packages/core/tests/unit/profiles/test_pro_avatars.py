from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.profiles import ProfileError, ProfileLimitError

if TYPE_CHECKING:
    from penzo.families import FamilySession


class _AddOn:
    def __init__(self, licensed: bool) -> None:
        self.licensed = licensed

    def premium_designs(self, kind: str) -> bool:
        return self.licensed

    def avatars(self) -> list[dict[str, str]]:
        return [{"key": "rocket", "name": "Rocket"}]


def test_pro_avatars_lock_without_a_licence_and_stay_once_chosen(session: FamilySession) -> None:
    families, profiles = session._families, session.profiles
    families._addons = []
    born = date(1990, 1, 1)
    with pytest.raises(ProfileError):
        profiles.create("Ravi", "adult", date_of_birth=born, avatar="rocket")

    families._addons = [_AddOn(False)]  # type: ignore[list-item]
    assert "rocket" in families.avatars()
    assert families.locked_avatars() == ["rocket"]
    with pytest.raises(ProfileLimitError):
        profiles.create("Ravi", "adult", date_of_birth=born, avatar="rocket")

    families._addons = [_AddOn(True)]  # type: ignore[list-item]
    made = profiles.create("Ravi", "adult", date_of_birth=born, avatar="rocket")

    families._addons = []
    assert profiles.set_avatar(made.id, "rocket").avatar == "rocket"
