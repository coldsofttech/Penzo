"""The properties only tax regions have."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo._config import _ConfigEnum

if TYPE_CHECKING:
    from penzo.countries import Country
    from penzo.money import Currency

__all__: list[str] = []


class _TaxRegionText(_ConfigEnum):
    """The forms of a tax region. It has no members, so ``TaxRegion`` can extend it."""

    @property
    def country(self) -> Country:
        """The country of the region, such as ``Country.GB`` for ``UK``."""
        from penzo.countries import Country

        return Country(self._row()["country"])

    @property
    def currency(self) -> Currency:
        """The usual currency of the region, such as ``Currency.GBP`` for ``UK``."""
        from penzo.money import Currency

        return Currency(self._row()["currency"])
