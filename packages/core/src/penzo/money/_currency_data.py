"""The currency data and the properties only currencies have."""

from __future__ import annotations

from typing import Any

from penzo._config import _CURRENCIES_FILE, _ConfigEnum, _load_table

__all__: list[str] = []


def _load() -> dict[str, Any]:
    """Return the currencies, by code."""
    return _load_table(_CURRENCIES_FILE, "currencies")


class _CurrencyText(_ConfigEnum):
    """The forms of a currency. It has no members, so ``Currency`` can extend it."""

    @property
    def symbol(self) -> str:
        """The symbol, such as ``£`` for GBP, or the code where there is no common one."""
        symbol: str = self._row()["symbol"]
        return symbol

    @property
    def decimal_separator(self) -> str:
        """The default mark before the decimal places, such as ``.`` for GBP."""
        mark: str = self._row()["decimal_separator"]
        return mark

    @property
    def thousands_separator(self) -> str:
        """The default mark between groups of three digits, such as ``,`` for GBP."""
        mark: str = self._row()["thousands_separator"]
        return mark

    @property
    def digit_groups(self) -> tuple[int, int]:
        """The size of the last group of digits and of those before it: ``(3, 2)`` for lakhs."""
        last, others = self._row().get("digit_groups", (3, 3))
        return last, others
