"""The installed add-ons that take a licence.

Such an add-on has a ``license`` attribute with ``check``, ``allowed``, ``install`` and
``remove``, and names itself in ``license.kit.spec``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any

__all__: list[str] = []


def _licensed_addons(host: object) -> list[Any]:
    """Return the licence of every installed add-on that takes one."""
    from penzo.addons._discover import _load_addons

    found = (getattr(addon, "license", None) for addon in _load_addons(host))
    return [each for each in found if each is not None]
