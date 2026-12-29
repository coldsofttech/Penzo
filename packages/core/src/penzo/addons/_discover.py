from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._contracts._contract import Addon

_ENTRY_POINT_GROUP = "penzo.addons"

__all__: list[str] = []


def _load_addons(host: object | None) -> list[Addon]:
    """Load every add-on registered under the entry-point group, passing each the host.

    A broken add-on is skipped and logged by entry point name only.
    """
    import importlib.metadata
    import logging

    logger = logging.getLogger(__name__)
    addons: list[Addon] = []
    for entry_point in importlib.metadata.entry_points(group=_ENTRY_POINT_GROUP):
        try:
            addon_cls = entry_point.load()
            addons.append(addon_cls(host))
        except Exception:
            logger.warning("Failed to load add-on from entry point %s", entry_point.name)
    return addons
