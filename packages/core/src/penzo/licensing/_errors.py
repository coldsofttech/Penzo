from __future__ import annotations

__all__ = ["LicenseError", "NoAddonsError"]


class LicenseError(Exception):
    """A licence could not be used."""


class NoAddonsError(LicenseError):
    """No add-on that takes a licence is installed."""
