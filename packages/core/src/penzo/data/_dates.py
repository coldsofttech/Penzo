from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date


def parse_statement_date(value: object) -> date:
    """Parse a statement date from various input types.

    Args:
        value: The value to parse, either a date object, ISO string, or other type.

    Returns:
        The parsed date object.

    Raises:
        DataError: If the value is not a valid date or ISO string.
    """
    from datetime import date, datetime

    from ._errors import DataError

    if isinstance(value, datetime):
        raise DataError("Statement date must be a plain date, not a datetime.")
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise DataError("Statement date is not a valid ISO date (YYYY-MM-DD).") from None
    raise DataError(f"Statement date must be a date or ISO string, not {type(value).__name__}.")
