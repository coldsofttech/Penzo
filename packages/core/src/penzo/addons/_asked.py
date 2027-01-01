"""Asking the add-ons a question only they can answer."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.families import FamilySession

__all__: list[str] = []


def _asked(family: FamilySession, method: str, *args: Any) -> Any:
    """Return the first answer an add-on gives, None if none does or it fails."""
    import logging

    for addon in family._families._loaded_addons():
        ask = getattr(addon, method, None)
        if ask is None:
            continue
        try:
            answer = ask(*args)
        except Exception:
            logging.getLogger(__name__).warning(
                "Addon %s raised during %s()", addon.__class__.__name__, method
            )
            continue
        if answer is not None:
            return answer
    return None


def _hook(family: FamilySession, method: str) -> Callable[..., Any] | None:
    """Return the first add-on's method of that name. Its errors reach the caller."""
    for addon in family._families._loaded_addons():
        ask: Callable[..., Any] | None = getattr(addon, method, None)
        if ask is not None:
            return ask
    return None
