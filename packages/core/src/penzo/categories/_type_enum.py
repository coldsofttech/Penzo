"""``CategoryType``, built from the category data.

``_type_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _CATEGORIES_FILE, _config_enum

__all__ = ["CategoryType"]

CategoryType = _config_enum("CategoryType", _CATEGORIES_FILE, "types", module=__name__)
CategoryType.__doc__ = "How a category counts in totals."
