from __future__ import annotations

from ._country_enum import Country

__all__: list[str] = []


def country_codes() -> list[str]:
    """Return the ISO 3166-1 two letter country codes, in order."""
    return sorted(country.value for country in Country)
