"""What can go wrong with a transaction."""

__all__ = [
    "LockedValueError",
    "TransactionError",
    "TransactionLimitError",
    "TransactionNotFoundError",
]


class TransactionError(ValueError):
    """A detail of a transaction is not allowed."""


class LockedValueError(TransactionError):
    """An imported value cannot be changed."""


class TransactionNotFoundError(LookupError):
    """The profile has no such transaction."""


class TransactionLimitError(Exception):
    """The plan does not include this."""
