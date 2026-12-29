"""What an add-on may carry out for Penzo."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.families import FamilySession

__all__: list[str] = []


class _ActionsAddon(Protocol):
    def actions(self) -> dict[str, Callable[[FamilySession, dict[str, Any]], dict[str, Any]]]:
        """Optional. Get the Pro actions this add-on carries out, by name.

        Raise when the add-on is not licensed. Each action takes the signed-in session and the
        request's arguments, checks both, and returns a JSON-ready answer.
        """
        ...
