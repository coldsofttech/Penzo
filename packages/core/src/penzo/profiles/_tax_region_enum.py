"""``TaxRegion``, built from the tax region data.

``_tax_region_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _COUNTRIES_FILE, _config_enum

from ._tax_region_data import _TaxRegionText

__all__ = ["TaxRegion"]

TaxRegion = _config_enum(
    "TaxRegion", _COUNTRIES_FILE, "tax_regions", module=__name__, base=_TaxRegionText
)
TaxRegion.__doc__ = "Where a profile pays tax."
