from __future__ import annotations

__all__ = ["DuplicateInstitutionError", "InstitutionError", "InstitutionNotFoundError"]


class InstitutionError(ValueError):
    """Raised when an institution detail is invalid or a change is not possible."""


class DuplicateInstitutionError(InstitutionError):
    """Raised when an institution with this name already exists."""


class InstitutionNotFoundError(InstitutionError):
    """Raised when the family has no such custom institution."""
