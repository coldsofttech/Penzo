"""What each profile chose for the home page widgets."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any, TypeGuard

from ._window import _read, _save

_NAME = "home_widgets"
_PATTERNS = {
    "size": re.compile("square|tall|wide|large|full"),
    "show": re.compile("total|type|bank|top3|top5|all|trend|account|institution|category|merchant"),
    "view": re.compile("in|out|both"),
    "parts": re.compile("chart|details|both"),
    "period": re.compile("[a-z0-9_]{0,32}"),
    "currency": re.compile("([A-Z]{3})?"),
    "scope": re.compile("own|family"),
    "sort": re.compile("balance|name"),
    "account": re.compile("[A-Za-z0-9-]{0,64}"),
}
# Settings that are on or off.
_SWITCHES = ("hidden", "trend", "grouped", "routes")
_COLUMNS = (0, 1, 2)
_COUNTS = (3, 5, 10)
_EXCLUDED_LIMIT = 500
# `money_in` and `money_out` were cards of their own; a saved layout may still name them.
_WIDGETS = (
    "accounts",
    "balance",
    "money",
    "money_2",
    "money_in",
    "money_out",
    "notifications",
    "recent",
    "review",
    "spending",
    "transfers",
    "usage",
)


def _ids(value: object) -> bool:
    """Whether it is a short list of account ids."""
    return (
        isinstance(value, list)
        and len(value) <= _EXCLUDED_LIMIT
        and all(isinstance(each, str) and len(each) <= 64 for each in value)
    )


def _allowed(name: str, value: object) -> bool:
    if name in _SWITCHES:
        return isinstance(value, bool)
    if name == "excluded":
        return _ids(value)
    if name == "column":
        return type(value) is int and value in _COLUMNS
    if name == "count":
        return type(value) is int and value in _COUNTS
    pattern = _PATTERNS.get(name)
    return pattern is not None and isinstance(value, str) and bool(pattern.fullmatch(value))


def _ordering(order: object) -> bool:
    """Whether it names known widgets, each once."""
    return (
        isinstance(order, list)
        and all(isinstance(each, str) and each in _WIDGETS for each in order)
        and len(set(order)) == len(order)
    )


def _configured(widget: str, settings: object) -> bool:
    return (
        widget in _WIDGETS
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
    saved = _read(_NAME, profile)
    return saved if _usable(saved) else {}


def _set_home_widgets(widgets: dict[str, Any], profile: str | None = None) -> None:
    """Save the widget settings.

    Raises:
        ValueError: If a setting or the profile is not usable.
    """
    if not _usable(widgets):
        raise ValueError("Unknown widget setting")
    _save(_NAME, widgets, profile)


_WIDGET_ACTIONS: dict[str, Callable[..., Any]] = {
    "get_home_widgets": _get_home_widgets,
    "set_home_widgets": _set_home_widgets,
}
