"""What callers get back about merchants."""

from __future__ import annotations

from dataclasses import dataclass

__all__: list[str] = []


@dataclass(frozen=True)
class MerchantInfo:
    """A merchant the family added, and the category it belongs to."""

    id: str
    name: str
    category_id: str | None
    shared: bool
