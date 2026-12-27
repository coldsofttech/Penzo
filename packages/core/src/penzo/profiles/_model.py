from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import TYPE_CHECKING

from ._avatar_enum import Avatar
from ._tax_region_enum import TaxRegion

if TYPE_CHECKING:
    from datetime import datetime


class ProfileType(StrEnum):
    """Whether a profile is for someone 18 or over, or under 18."""

    ADULT = "adult"
    JUNIOR = "junior"


@dataclass(frozen=True)
class Profile:
    """A person in a family. The date of birth is left out of ``repr`` so it is not logged."""

    id: str
    name: str
    type: ProfileType
    avatar: str
    tax_region: TaxRegion
    created_at: datetime
    date_of_birth: date | None = field(default=None, repr=False)
    archived_at: datetime | None = None

    def age_on(self, on: date) -> int | None:
        """Return the age in whole years on a date, or None when there is no date of birth.

        Someone born on 29 February has their birthday on 1 March in other years.

        Raises:
            ProfileError: If ``on`` is before the date of birth.
        """
        from ._validate import _age

        return None if self.date_of_birth is None else _age(self.date_of_birth, on)


__all__ = ["Avatar", "Profile", "ProfileType", "TaxRegion"]
