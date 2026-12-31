"""The native actions the page may call."""

from __future__ import annotations

from typing import TYPE_CHECKING

from penzo_desktop._preferences import (
    _read_account_columns,
    _read_accounts_scope,
    _read_accounts_view,
    _read_category_columns,
    _read_institution_columns,
    _read_merchant_columns,
    _read_notification_columns,
    _read_page_size,
    _read_profile_columns,
    _read_rail_expanded,
    _read_theme,
    _read_transaction_columns,
    _save_account_columns,
    _save_accounts_scope,
    _save_accounts_view,
    _save_category_columns,
    _save_institution_columns,
    _save_merchant_columns,
    _save_notification_columns,
    _save_page_size,
    _save_profile_columns,
    _save_rail_expanded,
    _save_theme,
    _save_transaction_columns,
)
from penzo_desktop._preferences._missing_months import _CLOSED_MONTH_ACTIONS
from penzo_desktop._preferences._money_colours import _read_money_colours, _save_money_colours
from penzo_desktop._preferences._widgets import _WIDGET_ACTIONS
from penzo_desktop._settings import _TITLE, _VERSION

if TYPE_CHECKING:
    from collections.abc import Callable
    from typing import Any

_LOG_LIMIT = 200


def _app_info() -> dict[str, str]:
    """What the page may ask the app about itself."""
    return {"name": _TITLE, "version": _VERSION}


def _get_theme(profile: str | None = None) -> str:
    return _read_theme(profile)


def _set_theme(theme: str, profile: str | None = None) -> None:
    _save_theme(theme, profile)


def _get_rail_expanded(profile: str | None = None) -> bool:
    return _read_rail_expanded(profile)


def _set_rail_expanded(expanded: bool, profile: str | None = None) -> None:
    _save_rail_expanded(expanded, profile)


def _get_accounts_view(profile: str | None = None) -> str:
    return _read_accounts_view(profile)


def _set_accounts_view(view: str, profile: str | None = None) -> None:
    _save_accounts_view(view, profile)


def _get_money_colours(profile: str | None = None) -> dict[str, str]:
    return _read_money_colours(profile)


def _set_money_colours(colours: dict[str, str], profile: str | None = None) -> None:
    _save_money_colours(colours, profile)


def _get_accounts_scope(profile: str | None = None) -> str:
    return _read_accounts_scope(profile)


def _set_accounts_scope(scope: str, profile: str | None = None) -> None:
    _save_accounts_scope(scope, profile)


def _get_account_columns(profile: str | None = None) -> list[str]:
    return _read_account_columns(profile)


def _set_account_columns(columns: list[str], profile: str | None = None) -> None:
    _save_account_columns(columns, profile)


def _get_category_columns(profile: str | None = None) -> list[str]:
    return _read_category_columns(profile)


def _set_category_columns(columns: list[str], profile: str | None = None) -> None:
    _save_category_columns(columns, profile)


def _get_merchant_columns(profile: str | None = None) -> list[str]:
    return _read_merchant_columns(profile)


def _set_merchant_columns(columns: list[str], profile: str | None = None) -> None:
    _save_merchant_columns(columns, profile)


def _get_transaction_columns(profile: str | None = None) -> list[str]:
    return _read_transaction_columns(profile)


def _set_transaction_columns(columns: list[str], profile: str | None = None) -> None:
    _save_transaction_columns(columns, profile)


def _get_institution_columns(profile: str | None = None) -> list[str]:
    return _read_institution_columns(profile)


def _set_institution_columns(columns: list[str], profile: str | None = None) -> None:
    _save_institution_columns(columns, profile)


def _get_notification_columns(profile: str | None = None) -> list[str]:
    return _read_notification_columns(profile)


def _set_notification_columns(columns: list[str], profile: str | None = None) -> None:
    _save_notification_columns(columns, profile)


def _get_profile_columns(profile: str | None = None) -> list[str]:
    return _read_profile_columns(profile)


def _set_profile_columns(columns: list[str], profile: str | None = None) -> None:
    _save_profile_columns(columns, profile)


def _get_page_size(profile: str | None = None) -> int:
    return _read_page_size(profile)


def _set_page_size(size: int, profile: str | None = None) -> None:
    _save_page_size(size, profile)


def _log_ui_error(name: str, where: str) -> None:
    """Record that the page crashed: the kind of error and the component, never its message."""
    import logging

    # One line, bounded: the page's text must not be able to forge log records.
    safe = [" ".join(str(value).split())[:_LOG_LIMIT] for value in (name, where)]
    logging.getLogger(__name__).error("UI error %s in %s", *safe)


_ACTIONS: dict[str, Callable[..., Any]] = {
    **_WIDGET_ACTIONS,
    **_CLOSED_MONTH_ACTIONS,
    "app_info": _app_info,
    "get_theme": _get_theme,
    "set_theme": _set_theme,
    "get_rail_expanded": _get_rail_expanded,
    "set_rail_expanded": _set_rail_expanded,
    "get_accounts_view": _get_accounts_view,
    "set_accounts_view": _set_accounts_view,
    "get_accounts_scope": _get_accounts_scope,
    "set_accounts_scope": _set_accounts_scope,
    "get_account_columns": _get_account_columns,
    "set_account_columns": _set_account_columns,
    "get_category_columns": _get_category_columns,
    "set_category_columns": _set_category_columns,
    "get_merchant_columns": _get_merchant_columns,
    "set_merchant_columns": _set_merchant_columns,
    "get_transaction_columns": _get_transaction_columns,
    "set_transaction_columns": _set_transaction_columns,
    "get_institution_columns": _get_institution_columns,
    "set_institution_columns": _set_institution_columns,
    "get_notification_columns": _get_notification_columns,
    "set_notification_columns": _set_notification_columns,
    "get_profile_columns": _get_profile_columns,
    "set_profile_columns": _set_profile_columns,
    "get_money_colours": _get_money_colours,
    "set_money_colours": _set_money_colours,
    "get_page_size": _get_page_size,
    "set_page_size": _set_page_size,
    "log_ui_error": _log_ui_error,
}
