from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.countries import Country

    from ._institution import InstitutionKind

__all__ = ["InstitutionInfo"]


@dataclass(frozen=True)
class InstitutionInfo:
    """An institution the family can use: a shipped one, or one its admin created."""

    name: str
    kind: InstitutionKind
    country: Country | None = None
    id: str | None = None

    @property
    def custom(self) -> bool:
        """Whether the family's admin created it. Only these can be changed."""
        return self.id is not None
