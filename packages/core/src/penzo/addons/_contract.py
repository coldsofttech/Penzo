from __future__ import annotations

from typing import Protocol

__all__ = ["Addon"]


class Addon(Protocol):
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
