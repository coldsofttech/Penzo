from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

    from ._kind_enum import NotificationKind

__all__ = ["Notification"]


@dataclass(frozen=True)
class Notification:
    """Something for one profile to know. ``resolved`` ones are history."""

    id: str
    kind: NotificationKind
    title: str
    text: str
    created_at: datetime
    read: bool
    resolved: bool
    outcome: str | None = None


@dataclass(frozen=True)
class _Entry:
    """Something that is true now, which a notification should say."""

    subject_key: str
    title: str
    text: str
    added_at: datetime
