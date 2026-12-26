from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._contract import Addon

__all__: list[str] = []

_FREE_FAMILY_LIMIT = 1
_FREE_PROFILE_LIMITS = {"adult": 2, "junior": 1}


def _family_limit(host: object | None, addons: list[Addon] | None = None) -> int | None:
    """Calculate the maximum family limit across all addons.

    Loads the add-ons, each given the host, unless already loaded ones are passed.
    """
    from ._discover import _load_addons

    if addons is None:
        addons = _load_addons(host)
    return _highest_limit(addons, "family_limit", _FREE_FAMILY_LIMIT)


def _profile_limit(profile_type: str, addons: list[Addon]) -> int | None:
    """Calculate how many profiles of a type a family may have across all addons."""
    free = _FREE_PROFILE_LIMITS[profile_type]
    return _highest_limit(addons, "profile_limit", free, profile_type)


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
        if isinstance(limit, int) and not isinstance(limit, bool) and limit > 0:
            highest = max(highest, limit)
        else:
            logger.warning(
                "Addon %s returned invalid %s(): %r", addon.__class__.__name__, method, limit
            )

    return highest
