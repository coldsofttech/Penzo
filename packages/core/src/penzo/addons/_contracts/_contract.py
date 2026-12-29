from __future__ import annotations

from typing import Any, Protocol

from ._actions_contract import _ActionsAddon
from ._categorising_contract import _CategorisingAddon
from ._currency_contract import _CurrencyAddon
from ._importing_contract import _ImportingAddon
from ._linking_contract import _LinkingAddon

__all__ = ["Addon"]


class Addon(
    _ActionsAddon, _CategorisingAddon, _CurrencyAddon, _ImportingAddon, _LinkingAddon, Protocol
):
    """A plugin that extends penzo functionality.

    Add-ons are registered under the entry-point group `penzo.addons` and
    are constructed with one argument: the host object Penzo passes, or
    None when Penzo has no settings file to share (then the add-on is Free).
    They say how many active families a computer may have, and how many profiles a family,
    and how many accounts a profile.
    """

    def __init__(self, host: object | None) -> None:
        """Create the add-on.

        Args:
            host: What Penzo passes the add-on, or None.
        """
        ...

    def family_limit(self) -> int | None:
        """Get the maximum number of active families allowed.

        Must return 1, the Free limit, when the add-on is not licensed.

        Returns:
            The maximum number of active families, or None for unlimited.
        """
        ...

    def profile_limit(self, profile_type: str) -> int | None:
        """Get the maximum number of active profiles of a type in one family.

        Optional: an add-on without it leaves the Free limits of 2 adults and 1 junior.

        Args:
            profile_type: ``"adult"`` or ``"junior"``.

        Returns:
            The maximum, or None for unlimited.
        """
        ...

    def account_limit(self, group: str, profile_type: str) -> int | None:
        """Get the maximum number of open accounts of a group for one profile.

        Optional: an add-on without it leaves the Free limits.

        Args:
            group: ``"current"``, ``"savings"`` (savings and other) or ``"credit"``.
            profile_type: ``"adult"`` or ``"junior"``.

        Returns:
            The maximum, or None for unlimited.
        """
        ...

    def custom_institution_limit(self) -> int | None:
        """Get the maximum number of custom institutions a family can add.

        Optional: an add-on without it leaves the Free limit.

        Returns:
            The maximum, or None for unlimited.
        """
        ...

    def institutions(self) -> list[dict[str, Any]]:
        """Get the institutions this add-on adds to Penzo's own.

        Optional. Return every entry whether or not the add-on is licensed, so that names already
        in use stay recognised.

        Returns:
            Entries with ``name``, ``kind``, ``countries`` (may be empty) and ``available``,
            which says whether it can be newly chosen.
        """
        ...

    def premium_designs(self, kind: str) -> bool:
        """Say whether the Pro designs of a kind can be chosen.

        Optional: an add-on without it leaves only the Free ones.

        Args:
            kind: ``"icons"`` for category icons, or ``"avatars"``.
        """
        ...

    def balance_warnings(self) -> bool:
        """Say whether a statement's running-balance mismatch is warned about.

        Optional: an add-on without it leaves the warning off.
        """
        ...

    def multi_file_import(self) -> bool:
        """Say whether several statement files can be chosen at once.

        Optional: an add-on without it leaves one file at a time.
        """
        ...

    def money_breakdowns(self) -> bool:
        """Say whether money can be broken down by month, category and merchant. Optional."""
        ...

    def icons(self) -> list[dict[str, Any]]:
        """Get the category icons this add-on adds to the free ones.

        Optional. Return every entry whether or not the add-on is licensed;
        ``premium_designs("icons")`` says whether they can be chosen.

        Returns:
            Entries with ``name`` (a Bootstrap icon), ``categories`` and ``tags`` (search words).
        """
        ...

    def avatars(self) -> list[dict[str, Any]]:
        """Get the profile avatars this add-on adds to the free ones.

        Optional. Return every entry whether or not the add-on is licensed;
        ``premium_designs("avatars")`` says whether they can be chosen.

        Returns:
            Entries with ``key`` (at most 20 characters) and ``name``.
        """
        ...

    def category_limit(self, source: str) -> int | None:
        """Get the maximum number of custom categories, or of subcategories.

        Optional: an add-on without it leaves the Free limits.

        Args:
            source: ``"custom"`` for the family's own categories, or ``"subcategory"`` for the
                number in any one category.

        Returns:
            The maximum, or None for unlimited.
        """
        ...

    def custom_merchant_limit(self) -> int | None:
        """Get the maximum number of custom merchants a family may add.

        Optional: an add-on without it leaves the Free limit.

        Returns:
            The maximum, or None for unlimited.
        """
        ...

    def merchant_keywords(self) -> bool:
        """Say whether the family may add its own merchant keywords. Optional; off on Free."""
        ...

    def categories(self) -> list[dict[str, Any]]:
        """Get the categories this add-on adds to Penzo's own.

        Optional. Return every entry whether or not the add-on is licensed.

        Returns:
            Entries with ``key``, ``name``, ``type``, ``subcategories`` (each with ``key`` and
            ``name``) and ``available``. A ``key`` of Penzo's own adds subcategories to it.
        """
        ...

    def merchant_types(self) -> list[dict[str, Any]]:
        """Get the merchant types this add-on adds to Penzo's own.

        Returns:
            Entries with ``key``, ``name``, ``available`` and ``icon`` (a Bootstrap icon).
        """
        ...

    def merchants(self) -> list[dict[str, Any]]:
        """Get the merchants this add-on recognises in statement descriptions.

        Optional. Return only what is licensed.

        Returns:
            Entries with ``name``, ``match`` (words), ``category``
            (``"<category key>.<subcategory key>"``) and optionally ``type``, a merchant type, and
            ``region``, one of ``uk``, ``india``, ``us`` or ``global``.
        """
        ...
