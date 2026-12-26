from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime

__all__ = ["Notification", "NotificationKind"]


class NotificationKind(StrEnum):
    """What a notification is about."""

    APPROVAL = "approval"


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
