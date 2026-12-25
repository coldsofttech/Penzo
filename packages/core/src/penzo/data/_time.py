from __future__ import annotations

from datetime import UTC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime


def utc_now() -> datetime:
    """Return current timezone-aware UTC time.

    Returns:
        A timezone-aware datetime object representing the current UTC time.
    """
    from datetime import datetime

    return datetime.now(UTC)


def to_utc(value: datetime) -> datetime:
    """Convert a datetime to UTC.

    Args:
        value: The datetime to convert.

    Returns:
        A timezone-aware datetime in UTC.

    Raises:
        DataError: If the value is not a datetime or is not timezone-aware.
    """
    from datetime import datetime

    from ._errors import DataError

    if not isinstance(value, datetime):
        raise DataError(f"Timestamp must be a datetime, not {type(value).__name__}.")

    if value.tzinfo is None or value.utcoffset() is None:
        raise DataError("Timestamp must be timezone-aware; naive datetimes are rejected.")

    return value.astimezone(UTC)
