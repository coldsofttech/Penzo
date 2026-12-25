from __future__ import annotations


def new_id() -> str:
    """Generate a new UUID4 string.

    Returns:
        A new UUID4 string in canonical lowercase format.
    """
    import uuid

    return str(uuid.uuid4())


def parse_id(value: object) -> str:
    """Parse and validate a UUID string.

    Args:
        value: The value to parse, expected to be a string.

    Returns:
        The canonical lowercase UUID string.

    Raises:
        DataError: If the value is not a string or is not a valid UUID.
    """
    import uuid

    from ._errors import DataError

    if not isinstance(value, str):
        raise DataError(f"Id must be a UUID string, not {type(value).__name__}.")

    try:
        return str(uuid.UUID(value))
    except ValueError:
        raise DataError("Id is not a valid UUID.") from None
