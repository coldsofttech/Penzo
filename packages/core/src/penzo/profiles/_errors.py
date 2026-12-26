from __future__ import annotations


class ProfileError(ValueError):
    """Raised when a profile detail is invalid or the profile is not found."""


class DuplicateProfileError(ProfileError):
    """Raised when the family already has a profile with this name."""


class ProfileLimitError(ProfileError):
    """Raised when the plan allows no more profiles of this type."""


class ReadOnlyProfileError(ProfileError):
    """Raised when a profile is beyond the plan limit and cannot be changed."""


__all__ = ["DuplicateProfileError", "ProfileError", "ProfileLimitError", "ReadOnlyProfileError"]
