from __future__ import annotations

from typing import Protocol

__all__ = ["Addon"]


class Addon(Protocol):
    """A plugin that extends penzo functionality.

    Add-ons are registered under the entry-point group `penzo.addons` and
    are constructed with one argument: the host object Penzo passes, or
    None when Penzo has no settings file to share (then the add-on is Free).
    They provide a way to limit the number of active families on a computer.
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
