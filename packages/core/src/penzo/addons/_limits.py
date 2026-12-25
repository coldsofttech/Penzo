from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._contract import Addon

__all__: list[str] = []

_FREE_FAMILY_LIMIT = 1


def _family_limit(host: object | None, addons: list[Addon] | None = None) -> int | None:
    """Calculate the maximum family limit across all addons.

    Loads the add-ons, each given the host, unless already loaded ones are passed.
    """
    import logging

    from ._discover import _load_addons

    logger = logging.getLogger(__name__)
    if addons is None:
        addons = _load_addons(host)
    limits = []

    for addon in addons:
        try:
            limit = addon.family_limit()
        except Exception:
            logger.warning("Addon %s raised during family_limit()", addon.__class__.__name__)
            continue

        if limit is None:
            return None
        if isinstance(limit, int) and not isinstance(limit, bool) and limit > 0:
            limits.append(limit)
        else:
            logger.warning(
                "Addon %s returned invalid family_limit(): %r", addon.__class__.__name__, limit
            )

    if not limits:
        return _FREE_FAMILY_LIMIT
    return max(_FREE_FAMILY_LIMIT, max(limits))
