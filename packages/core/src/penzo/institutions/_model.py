from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from penzo.countries import Country

    from ._institution import InstitutionKind

__all__ = ["InstitutionInfo", "PendingInstitution"]


@dataclass(frozen=True)
class InstitutionInfo:
    """An institution the family can use: a shipped one, or one its admin created."""

    name: str
    kind: InstitutionKind
    country: Country | None = None
    id: str | None = None
    # Where it is offered. Empty means everywhere.
    countries: tuple[Country, ...] = ()
    # False while an added one is still only the admin's.
    shared: bool = True

    @property
    def custom(self) -> bool:
        """Whether the family's admin created it. Only these can be changed."""
        return self.id is not None


@dataclass(frozen=True)
class PendingInstitution:
    """A name typed on accounts that is not on the list, waiting for the admin."""

    name: str
    countries: tuple[Country, ...]
    profiles: tuple[str, ...]
    added_at: datetime
    # The signed-in profile's name, when it is one of ``profiles``.
    own_profile: str | None = None
