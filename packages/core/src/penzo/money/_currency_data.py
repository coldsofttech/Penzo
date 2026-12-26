"""The currency data and the properties only currencies have."""

from __future__ import annotations

from typing import Any

from penzo._config import _ConfigEnum, _load_table

__all__: list[str] = []

_SOURCE = ("currencies.penzo.toml", "currencies")


def _load() -> dict[str, Any]:
    """Return the currencies, by code."""
    return _load_table(*_SOURCE)


class _CurrencyText(_ConfigEnum):
    """The forms of a currency. It has no members, so ``Currency`` can extend it."""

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
