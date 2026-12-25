from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.types import TypeDecorator

if TYPE_CHECKING:
    from sqlalchemy.engine import Dialect


__all__: list[str] = []


class _UtcDateTime(TypeDecorator[datetime]):
    """A SQLAlchemy type decorator for storing timezone-aware UTC datetimes as ISO strings."""

    impl = String(40)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> str | None:
        """Convert a Python datetime to an ISO format string for database storage."""
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Datetime must be timezone-aware.")
        return value.astimezone(UTC).isoformat()

    def process_result_value(self, value: str | None, dialect: Dialect) -> datetime | None:
        """Convert an ISO format string from the database to a timezone-aware UTC datetime."""
        if value is None:
            return None
        return datetime.fromisoformat(value)
