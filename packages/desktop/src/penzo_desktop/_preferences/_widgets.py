"""What each profile chose for the home page widgets."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeGuard

from ._window import _read, _save


def _ids(value: object) -> bool:
    """Whether it is a short list of account ids."""
    from penzo_desktop._settings import _WIDGETS

    return (
        isinstance(value, list)
        and len(value) <= _WIDGETS["excluded_limit"]
        and all(isinstance(each, str) and len(each) <= 64 for each in value)
    )


def _allowed(name: str, value: object) -> bool:
    import re

    from penzo_desktop._settings import _WIDGETS

    if name in _WIDGETS["switches"]:
        return isinstance(value, bool)
    if name == "excluded":
        return _ids(value)
    if name == "column":
        return type(value) is int and value in _WIDGETS["columns"]
    if name == "count":
        return type(value) is int and value in _WIDGETS["counts"]
    pattern = _WIDGETS["patterns"].get(name)
    return pattern is not None and isinstance(value, str) and bool(re.fullmatch(pattern, value))


def _ordering(order: object) -> bool:
    """Whether it names known widgets, each once."""
    from penzo_desktop._settings import _WIDGETS

    return (
        isinstance(order, list)
        and all(isinstance(each, str) and each in _WIDGETS["ids"] for each in order)
        and len(set(order)) == len(order)
    )


def _configured(widget: str, settings: object) -> bool:
    from penzo_desktop._settings import _WIDGETS

    return (
        widget in _WIDGETS["ids"]
        and isinstance(settings, dict)
        and all(_allowed(name, value) for name, value in settings.items())
    )


def _usable(widgets: object) -> TypeGuard[dict[str, Any]]:
    return isinstance(widgets, dict) and all(
        _ordering(value) if key == "order" else _configured(key, value)
        for key, value in widgets.items()
    )


def _get_home_widgets(profile: str | None = None) -> dict[str, Any]:
    """Return the profile's widget settings; anything unusable reads as none."""
    from penzo_desktop._settings import _WIDGETS

    saved = _read(_WIDGETS["name"], profile)
    return saved if _usable(saved) else {}


def _set_home_widgets(widgets: dict[str, Any], profile: str | None = None) -> None:
    """Save the widget settings.

    Raises:
        ValueError: If a setting or the profile is not usable.
    """
    if not _usable(widgets):
        raise ValueError("Unknown widget setting")
    from penzo_desktop._settings import _WIDGETS

    _save(_WIDGETS["name"], widgets, profile)


_WIDGET_ACTIONS: dict[str, Callable[..., Any]] = {
    "get_home_widgets": _get_home_widgets,
    "set_home_widgets": _set_home_widgets,
}
