"""``MerchantType``, built from the merchant data.

``_type_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it with
``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _MERCHANTS_FILE, _config_enum

__all__ = ["MerchantType"]

MerchantType = _config_enum("MerchantType", _MERCHANTS_FILE, "merchant_type", module=__name__)
MerchantType.__doc__ = "What kind of merchant it is, such as a shop or a utility."
