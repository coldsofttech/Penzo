"""The Pro actions that licensed add-ons carry out."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.families import FamilySession

__all__: list[str] = []


def _addon_actions(host: object | None) -> dict[str, Callable[..., dict[str, Any]]]:
    """Return the actions of the licensed add-ons, by name."""
    from ._discover import _load_addons

    found: dict[str, Callable[..., dict[str, Any]]] = {}
    for addon in _load_addons(host):
        try:
            found.update(addon.actions())
        except Exception:  # noqa: S112 - no actions, not licensed or broken: offer nothing
            continue
    return found


def _run_addon_action(
    host: object | None, name: str, session: FamilySession, arguments: dict[str, Any]
) -> dict[str, Any]:
    from penzo.families import NotAllowedError

    action = _addon_actions(host).get(name)
    if action is None:
        raise NotAllowedError("This needs Pro.")
    return action(session, arguments)
