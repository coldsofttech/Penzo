"""The native actions the page may call."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo_desktop._preferences import _read_theme, _save_theme
from penzo_desktop._settings import _TITLE, _VERSION

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

_LOG_LIMIT = 200


def _app_info() -> dict[str, str]:
    """What the page may ask the app about itself."""
    return {"name": _TITLE, "version": _VERSION}


def _get_theme() -> str:
    return _read_theme()


def _set_theme(theme: str) -> None:
    _save_theme(theme)


def _log_ui_error(name: str, where: str) -> None:
    """Record that the page crashed: the kind of error and the component, never its message."""
    import logging

    # One line, bounded: the page's text must not be able to forge log records.
    safe = [" ".join(str(value).split())[:_LOG_LIMIT] for value in (name, where)]
    logging.getLogger(__name__).error("UI error %s in %s", *safe)


_ACTIONS: dict[str, Callable[..., Any]] = {
    "app_info": _app_info,
    "get_theme": _get_theme,
    "set_theme": _set_theme,
    "log_ui_error": _log_ui_error,
}
