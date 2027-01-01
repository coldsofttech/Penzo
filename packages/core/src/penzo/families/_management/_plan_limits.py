"""What the plan and the add-ons give a family."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from builtins import list as list_type

    from penzo.addons._contracts._contract import Addon

__all__: list[str] = []


class _PlanLimits:
    """Mixin that asks the add-ons about limits and extra data."""

    _host: object | None
    _addons: list_type[Addon] | None

    def _account_limit(self, group: str, profile_type: str) -> int | None:
        """Return the plan's limit on a profile's accounts of a group."""
        from penzo.addons._limits import _account_limit

        return _account_limit(group, profile_type, self._loaded_addons())

    def _custom_institution_limit(self) -> int | None:
        """Return the plan's limit on a family's custom institutions."""
        from penzo.addons._limits import _custom_institution_limit

        return _custom_institution_limit(self._loaded_addons())

    def _custom_merchant_limit(self) -> int | None:
        """Return the plan's limit on a family's custom merchants."""
        from penzo.addons._limits import _custom_merchant_limit

        return _custom_merchant_limit(self._loaded_addons())

    def _merchant_keywords(self) -> bool:
        """Say whether the plan lets a family add its own merchant keywords."""
        from penzo.addons._limits import _merchant_keywords

        return _merchant_keywords(self._loaded_addons())

    def _category_limit(self, source: str) -> int | None:
        """Return the plan's limit on custom categories or on subcategories."""
        from penzo.addons._limits import _category_limit

        return _category_limit(source, self._loaded_addons())

    def avatars(self) -> list_type[str]:
        """Return the free avatars, then those the add-ons add."""
        from penzo.profiles import Avatar

        return [*(avatar.value for avatar in Avatar), *self._added_avatars()]

    def premium_avatars(self) -> list_type[str]:
        """Return the avatars the add-ons add, whether or not they can be chosen."""
        return self._added_avatars()

    def locked_avatars(self) -> list_type[str]:
        """Return the avatars the plan does not let a profile choose."""
        return [] if self._premium_designs("avatars") else self._added_avatars()

    def _added_avatars(self) -> list_type[str]:
        """Return the add-on avatars. A malformed entry, or a free one, is left out."""
        from penzo.profiles import Avatar

        free = {avatar.value for avatar in Avatar}
        keys = (entry.get("key") for entry in self._addon_entries("avatars"))
        return list(dict.fromkeys(k for k in keys if isinstance(k, str) and k not in free))

    def _premium_designs(self, kind: str) -> bool:
        """Say whether the plan unlocks the Pro ``icons`` or ``avatars``."""
        from penzo.addons._limits import _premium_designs

        return _premium_designs(kind, self._loaded_addons())

    def _balance_warnings(self) -> bool:
        """Say whether the plan warns about a statement's running balance."""
        from penzo.addons._limits import _balance_warnings

        return _balance_warnings(self._loaded_addons())

    def _multi_file_import(self) -> bool:
        """Say whether the plan imports several statement files at once."""
        from penzo.addons._limits import _multi_file_import

        return _multi_file_import(self._loaded_addons())

    def _learns_categories(self) -> bool:
        """Say whether the plan remembers changed categories."""
        from penzo.addons._limits import _learns_categories

        return _learns_categories(self._loaded_addons())

    def _detects_recurring(self) -> bool:
        """Say whether the plan files repeating payments."""
        from penzo.addons._limits import _detects_recurring

        return _detects_recurring(self._loaded_addons())

    def _transfer_suggestions(self) -> bool:
        """Say whether the plan suggests transfers and leaves card payments out."""
        from penzo.addons._limits import _transfer_suggestions

        return _transfer_suggestions(self._loaded_addons())

    def _refund_links(self) -> bool:
        """Say whether the plan links refunds to payments."""
        from penzo.addons._limits import _refund_links

        return _refund_links(self._loaded_addons())

    def _multi_currency(self) -> bool:
        """Say whether the plan lets an account hold several currencies."""
        from penzo.addons._limits import _unlocked

        return _unlocked(self._loaded_addons(), "multi_currency_accounts")

    def _money_breakdowns(self) -> bool:
        """Say whether the plan breaks money down by month, category and merchant."""
        from penzo.addons._limits import _money_breakdowns

        return _money_breakdowns(self._loaded_addons())

    def _addon_entries(self, method: str) -> list_type[dict[str, Any]]:
        """Return the entries the add-ons add, such as their institutions."""
        from penzo.addons._limits import _addon_entries

        return _addon_entries(method, self._loaded_addons())

    def _loaded_addons(self) -> list_type[Addon]:
        """Return the add-ons, loading them on first use."""
        from penzo.addons._discover import _load_addons

        if self._addons is None:
            self._addons = _load_addons(self._host)
        return self._addons
