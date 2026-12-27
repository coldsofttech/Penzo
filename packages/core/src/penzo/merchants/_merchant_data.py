"""The properties only merchants have."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo._config import _ConfigEnum

if TYPE_CHECKING:
    from ._region_enum import MerchantRegion
    from ._type_enum import MerchantType

__all__: list[str] = []


class _MerchantText(_ConfigEnum):
    """The details of a merchant. It has no members, so ``Merchant`` can extend it."""

    @property
    def type(self) -> MerchantType:
        """What kind of merchant it is."""
        from ._type_enum import MerchantType

        return MerchantType(self._row()["type"])

    @property
    def category(self) -> str:
        """The default category, as ``<category key>.<subcategory key>``."""
        category: str = self._row()["category"]
        return category

    @property
    def region(self) -> MerchantRegion:
        """Where it trades."""
        from ._region_enum import MerchantRegion

        return MerchantRegion(self._row()["region"])
