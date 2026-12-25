from __future__ import annotations


class FamilyError(ValueError):
    """Raised when a family name or password is invalid or cannot be stored."""


class DuplicateFamilyError(FamilyError):
    """Raised when a family with the same name already exists."""


class FamilyLimitError(FamilyError):
    """Raised when creating a family would pass the limit of the current plan."""


class ReadOnlyFamilyError(FamilyError):
    """Raised when a family is read-only because the plan allows fewer families."""


__all__ = ["DuplicateFamilyError", "FamilyError", "FamilyLimitError", "ReadOnlyFamilyError"]
