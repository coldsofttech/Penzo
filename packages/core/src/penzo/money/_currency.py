from __future__ import annotations

from ._currency_data import _load
from ._errors import MoneyError


def _exponent(code: str) -> int:
    """Return the minor-unit exponent for a currency code."""
    if not isinstance(code, str):
        raise MoneyError("Currency code must be a string", [code])

    if len(code) != 3:
        raise MoneyError("Currency code must be exactly 3 characters", [code])

    if not code.isascii() or not code.isupper():
        raise MoneyError("Currency code must be uppercase ASCII letters", [code])

    try:
        return int(_load()[code]["decimals"])
    except KeyError:
        raise MoneyError(f"Unknown currency code: {code!r}", [code]) from None


def currency_codes() -> list[str]:
    """Return the known ISO currency codes, in order."""
    return sorted(_load())


__all__ = ["_exponent", "currency_codes"]
