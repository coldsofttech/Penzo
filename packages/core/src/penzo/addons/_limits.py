from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ._contracts._contract import Addon

__all__: list[str] = []


def _free_limits() -> dict[str, Any]:
    """Return what the Free plan allows, from the data file."""
    from penzo._config import _LIMITS_FILE, _load_table

    return _load_table(_LIMITS_FILE, "free")


def _family_limit(host: object | None, addons: list[Addon] | None = None) -> int | None:
    """Calculate the maximum family limit across all addons.

    Loads the add-ons, each given the host, unless already loaded ones are passed.
    """
    from ._discover import _load_addons

    if addons is None:
        addons = _load_addons(host)
    return _highest_limit(addons, "family_limit", _free_limits()["families"])


def _profile_limit(profile_type: str, addons: list[Addon]) -> int | None:
    """Calculate how many profiles of a type a family may have across all addons."""
    free = _free_limits()["profiles"][profile_type]
    return _highest_limit(addons, "profile_limit", free, profile_type)


def _account_limit(group: str, profile_type: str, addons: list[Addon]) -> int | None:
    """Calculate how many open accounts of a group a profile may have across all addons."""
    free = _free_limits()["accounts"][profile_type][group]
    return _highest_limit(addons, "account_limit", free, group, profile_type)


def _custom_institution_limit(addons: list[Addon]) -> int | None:
    """Calculate how many custom institutions a family may add across all addons."""
    free = _free_limits()["custom_institutions"]
    return _highest_limit(addons, "custom_institution_limit", free)


def _custom_merchant_limit(addons: list[Addon]) -> int | None:
    """Calculate how many custom merchants a family may add across all addons."""
    free = _free_limits()["custom_merchants"]
    return _highest_limit(addons, "custom_merchant_limit", free)


def _category_limit(source: str, addons: list[Addon]) -> int | None:
    """Calculate the limit on custom categories or on a category's subcategories."""
    free = _free_limits()["custom_categories" if source == "custom" else "subcategories"]
    return _highest_limit(addons, "category_limit", free, source)


def _premium_designs(kind: str, addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks the Pro icons and avatars."""
    return _unlocked(addons, "premium_designs", kind)


def _balance_warnings(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks running-balance warnings."""
    return _unlocked(addons, "balance_warnings")


def _merchant_keywords(addons: list[Addon]) -> bool:
    """Say whether any add-on lets a family add its own merchant keywords."""
    return _unlocked(addons, "merchant_keywords")


def _multi_file_import(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks choosing several statement files."""
    return _unlocked(addons, "multi_file_import")


def _money_breakdowns(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks money by month, category and merchant."""
    return _unlocked(addons, "money_breakdowns")


def _learns_categories(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks learning from changed categories."""
    return _unlocked(addons, "learns_categories")


def _detects_recurring(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks filing repeating payments."""
    return _unlocked(addons, "detects_recurring")


def _transfer_suggestions(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks suggesting transfers."""
    return _unlocked(addons, "transfer_suggestions")


def _refund_links(addons: list[Addon]) -> bool:
    """Say whether any add-on unlocks linking refunds to payments."""
    return _unlocked(addons, "refund_links")


def _unlocked(addons: list[Addon], method: str, *args: str) -> bool:
    """Say whether any add-on answers True. One without the method, or that fails, does not."""
    import logging

    for addon in addons:
        ask = getattr(addon, method, None)
        if ask is None:
            continue
        try:
            if ask(*args) is True:
                return True
        except Exception:
            logging.getLogger(__name__).warning(
                "Addon %s raised during %s()", addon.__class__.__name__, method
            )
    return False


def _addon_entries(method: str, addons: list[Addon]) -> list[dict[str, Any]]:
    """Return the entries the add-ons add. An add-on that fails adds none."""
    import logging

    entries: list[dict[str, Any]] = []
    for addon in addons:
        ask = getattr(addon, method, None)
        if ask is None:
            continue
        try:
            entries += [dict(entry) for entry in ask()]
        except Exception:
            logging.getLogger(__name__).warning(
                "Addon %s raised during %s()", addon.__class__.__name__, method
            )
    return entries


def _highest_limit(addons: list[Addon], method: str, free: int, *args: str) -> int | None:
    """Return the highest limit any add-on gives, None for no limit, never below Free.

    An add-on without the method says nothing about that limit.
    """
    import logging

    logger = logging.getLogger(__name__)
    highest = free

    for addon in addons:
        ask = getattr(addon, method, None)
        if ask is None:
            continue
        try:
            limit = ask(*args)
        except Exception:
            logger.warning("Addon %s raised during %s()", addon.__class__.__name__, method)
            continue

        if limit is None:
            return None
        if isinstance(limit, int) and not isinstance(limit, bool) and limit >= min(free, 1):
            highest = max(highest, limit)
        else:
            logger.warning(
                "Addon %s returned invalid %s(): %r", addon.__class__.__name__, method, limit
            )

    return highest
