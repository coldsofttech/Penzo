from __future__ import annotations

__all__ = ["CategoryError", "CategoryNotFoundError", "DuplicateCategoryError"]


class CategoryError(ValueError):
    """Raised when a category, merchant or rule is invalid or cannot be changed."""


class DuplicateCategoryError(CategoryError):
    """Raised when the name is already in use."""


class CategoryNotFoundError(CategoryError):
    """Raised when there is no such category, merchant or rule."""
