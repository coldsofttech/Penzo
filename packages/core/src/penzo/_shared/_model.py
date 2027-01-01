"""What waits for the admin."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

__all__: list[str] = []


@dataclass(frozen=True)
class PendingItem:
    """Something a profile added that waits for the admin."""

    id: str
    name: str
    added_by: str
    added_at: datetime
    subcategory: bool = False
