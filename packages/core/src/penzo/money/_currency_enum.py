"""``Currency``, built from the currency data.

``_currency_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates it
with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _config_enum

from ._currency_data import _CurrencyText

__all__ = ["Currency"]

Currency = _config_enum(
    "Currency", "currencies.penzo.toml", "currencies", module=__name__, base=_CurrencyText
)
Currency.__doc__ = 'An ISO currency code. Each member is also its code: ``Currency.GBP == "GBP"``.'
