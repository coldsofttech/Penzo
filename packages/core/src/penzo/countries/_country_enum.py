"""``Country``, built from the country data.

``_country_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _COUNTRIES_FILE, _config_enum

__all__ = ["Country"]

Country = _config_enum("Country", _COUNTRIES_FILE, "countries", module=__name__)
Country.__doc__ = "Every country and territory, by its ISO 3166-1 two letter code."
