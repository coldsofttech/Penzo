"""What callers get back about merchants."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._region_enum import MerchantRegion
    from ._type_enum import MerchantType

__all__: list[str] = []


@dataclass(frozen=True)
class MerchantInfo:
    """A merchant, and the category it belongs to. ``system`` marks one Penzo ships.

    ``keywords`` are the words shipped with it, which can't be changed. ``added_keywords`` are the
    family's own.
    """

    id: str
    name: str
    category_id: str | None
    shared: bool
    type: MerchantType | str | None = None
    system: bool = False
    region: MerchantRegion | None = None
    keywords: tuple[str, ...] = ()
    added_keywords: tuple[str, ...] = ()
