from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


@dataclass(frozen=True)
class Family:
    """An immutable family record; the password hash is never exposed."""

    id: str
    name: str
    created_at: datetime
    deleted_at: datetime | None = None
    is_primary: bool = False


__all__ = ["Family"]
