"""Response models for notifications."""

from datetime import datetime

from penzo.notifications import NotificationKind
from pydantic import BaseModel, ConfigDict


class _Notification(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    kind: NotificationKind
    title: str
    text: str
    created_at: datetime
    read: bool
    resolved: bool
    outcome: str | None
