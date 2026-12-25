from __future__ import annotations


class DataError(ValueError):
    """Raised when an id, timestamp or statement date is invalid."""


__all__ = ["DataError"]
