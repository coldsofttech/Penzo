"""Checking the region of a merchant."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._region_enum import MerchantRegion

__all__: list[str] = []


def _known_region(value: object) -> str | None:
    """Return the value if it is a region, else ``None``."""
    from ._region_enum import MerchantRegion

    return str(value) if value in set(MerchantRegion) else None


def _region_code(value: MerchantRegion | str | None) -> str | None:
    """Return the code to store for a region, ``None`` for no region."""
    if value is None:
        return None
    code = _known_region(value)
    if code is None:
        from penzo.categories._errors import CategoryError

        from ._region_enum import MerchantRegion

        raise CategoryError(f"Region must be one of: {', '.join(MerchantRegion)}.")
    return code
