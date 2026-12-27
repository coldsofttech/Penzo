"""``MerchantRegion``, built from the merchant data.

``_region_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _MERCHANTS_FILE, _config_enum

__all__ = ["MerchantRegion"]

MerchantRegion = _config_enum("MerchantRegion", _MERCHANTS_FILE, "merchant_region", module=__name__)
MerchantRegion.__doc__ = "Where a merchant trades: a country, or ``global`` for several."
