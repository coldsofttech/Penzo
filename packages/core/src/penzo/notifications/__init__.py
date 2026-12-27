"""What a profile should know about, kept until long after it has been dealt with."""

from __future__ import annotations

from ._errors import NotificationNotFoundError
from ._kind_enum import NotificationKind
from ._model import Notification
from ._repo import Notifications

__all__ = ["Notification", "NotificationKind", "NotificationNotFoundError", "Notifications"]
