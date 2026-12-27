"""``Merchant``, built from the merchant data.

``_merchant.pyi`` lists the members for type checkers and editors. pre-commit regenerates it with
``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _MERCHANTS_FILE, _config_enum

from ._merchant_data import _MerchantText

__all__ = ["Merchant"]

Merchant = _config_enum(
    "Merchant",
    _MERCHANTS_FILE,
    "merchant",
    module=__name__,
    base=_MerchantText,
    value="name",
)
Merchant.__doc__ = "A merchant shipped with Penzo. The value is its name."
