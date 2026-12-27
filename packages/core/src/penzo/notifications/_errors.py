from __future__ import annotations

__all__ = ["NotificationNotFoundError"]


class NotificationNotFoundError(ValueError):
    """Raised when the signed-in profile has no such notification."""
