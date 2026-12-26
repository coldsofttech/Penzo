from __future__ import annotations


class AccountError(ValueError):
    """Raised when an account detail is invalid or a change is not possible."""


class AccountNotFoundError(AccountError):
    """Raised when the signed-in profile has no such account."""


class AccountLimitError(AccountError):
    """Raised when the plan allows no more accounts of this type."""


class ReadOnlyAccountError(AccountError):
    """Raised when an account is beyond the plan limit and cannot be changed."""


__all__ = [
    "AccountError",
    "AccountLimitError",
    "AccountNotFoundError",
    "ReadOnlyAccountError",
]
