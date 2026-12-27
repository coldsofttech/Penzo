"""What callers get back."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._type_enum import CategoryType

__all__: list[str] = []


@dataclass(frozen=True)
class CategoryInfo:
    """A category, or a subcategory when ``parent_id`` is set.

    ``shared`` is false while only the profile that added it can use it.
    """

    id: str
    name: str
    type: CategoryType
    parent_id: str | None
    system: bool
    shared: bool
    custom: bool
    icon: str
