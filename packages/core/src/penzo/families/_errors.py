from __future__ import annotations


class FamilyError(ValueError):
    """Raised when a family name or password is invalid or cannot be stored."""


class DuplicateFamilyError(FamilyError):
    """Raised when a family with the same name already exists."""


class FamilyLimitError(FamilyError):
    """Raised when creating a family would pass the limit of the current plan."""


class ReadOnlyFamilyError(FamilyError):
    """Raised when a family is read-only because the plan allows fewer families."""


class FamilyHasProfilesError(FamilyError):
    """Raised when a family is deleted while it still has other profiles."""


class InvalidCredentialsError(FamilyError):
    """Raised when a family name, password or recovery key is wrong."""


class TooManyAttemptsError(FamilyError):
    """Raised when a family is locked out after too many wrong attempts."""

    def __init__(self, retry_after: float) -> None:
        """Record how many seconds to wait before trying again."""
        import math

        self.retry_after = max(1, math.ceil(retry_after))
        super().__init__(f"Too many wrong attempts. Try again in {self.retry_after} seconds.")


class FamilyLoggedOutError(FamilyError):
    """Raised when a logged out session is used."""


__all__ = [
    "DuplicateFamilyError",
    "FamilyError",
    "FamilyHasProfilesError",
    "FamilyLimitError",
    "FamilyLoggedOutError",
    "InvalidCredentialsError",
    "ReadOnlyFamilyError",
    "TooManyAttemptsError",
]


class NotAllowedError(FamilyError):
    """Raised when the signed-in profile may not do something, usually because it is not admin."""


class PasswordChangeRequiredError(NotAllowedError):
    """Raised when a temporary password must be replaced before anything else is done."""
