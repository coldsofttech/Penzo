from __future__ import annotations


class ProfileError(ValueError):
    """Raised when a profile detail is invalid or the profile is not found."""


class ProfileNotFoundError(ProfileError):
    """Raised when there is no such profile, or it was removed."""


class DuplicateProfileError(ProfileError):
    """Raised when the family already has a profile with this name."""


class ProfileLimitError(ProfileError):
    """Raised when the plan allows no more profiles of this type."""


class ProfileHasAccountsError(ProfileError):
    """Raised when removing a profile without saying what to do with its accounts."""


class ReadOnlyProfileError(ProfileError):
    """Raised when a profile is beyond the plan limit and cannot be changed."""


__all__ = [
    "DuplicateProfileError",
    "ProfileError",
    "ProfileHasAccountsError",
    "ProfileLimitError",
    "ProfileNotFoundError",
    "ReadOnlyProfileError",
]
