"""The saved theme and the actions that reach it."""

import logging
from pathlib import Path

import pytest

from penzo_desktop._actions import (
    _get_accounts_scope,
    _get_accounts_view,
    _get_rail_expanded,
    _get_theme,
    _log_ui_error,
    _set_accounts_scope,
    _set_accounts_view,
    _set_rail_expanded,
    _set_theme,
)
from penzo_desktop._preferences import _preferences_file
from penzo_desktop._table_preferences import (
    _read_account_columns,
    _read_category_columns,
    _read_institution_columns,
    _read_notification_columns,
    _read_page_size,
    _read_profile_columns,
    _save_account_columns,
    _save_category_columns,
    _save_institution_columns,
    _save_notification_columns,
    _save_page_size,
    _save_profile_columns,
)


def test_theme_is_light_until_one_is_saved() -> None:
    assert _get_theme() == "light"


def test_saved_theme_is_read_back(tmp_path: Path) -> None:
    _set_theme("dark")

    assert _get_theme() == "dark"
    assert _preferences_file().is_relative_to(tmp_path)


def test_unknown_theme_is_refused() -> None:
    with pytest.raises(ValueError, match="theme"):
        _set_theme("pink")


@pytest.mark.parametrize("text", ["not json", "[]", '{"theme": "pink"}'])
def test_unusable_file_falls_back_to_light(text: str) -> None:
    _set_theme("dark")
    _preferences_file().write_text(text, encoding="utf-8")

    assert _get_theme() == "light"


def test_ui_errors_are_logged_on_one_line(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.ERROR):
        _log_ui_error("TypeError\nforged", "App")

    assert caplog.messages == ["UI error TypeError forged in App"]


def test_menu_is_collapsed_until_left_expanded() -> None:
    assert _get_rail_expanded("alex") is False

    _set_rail_expanded(True, "alex")

    assert _get_rail_expanded("alex") is True


def test_each_profile_keeps_its_own_choices() -> None:
    _set_rail_expanded(True, "alex")
    _set_accounts_view("rows", "alex")
    _set_theme("dark", "alex")
    _set_theme("light", "sam")

    assert _get_theme("alex") == "dark"
    assert _get_theme("sam") == "light"
    assert _get_rail_expanded("sam") is False
    assert _get_accounts_view("sam") == "rows"
    assert _get_accounts_view("alex") == "rows"


def test_sign_in_screen_and_new_profiles_use_the_last_theme() -> None:
    _set_theme("dark", "alex")

    assert _get_theme() == "dark"
    assert _get_theme("riley") == "dark"


def test_menu_state_must_be_a_boolean() -> None:
    with pytest.raises(ValueError, match="true or false"):
        _set_rail_expanded("yes", "alex")  # type: ignore[arg-type]


def test_unknown_accounts_view_is_refused() -> None:
    with pytest.raises(ValueError, match="view"):
        _set_accounts_view("table", "alex")


@pytest.mark.parametrize("profile", ["", "x" * 37, 5])
def test_unusable_profile_is_refused(profile: str) -> None:
    with pytest.raises(ValueError, match="profile"):
        _set_accounts_view("rows", profile)


def test_account_columns_are_remembered_per_profile() -> None:
    hidden = {"number", "code"}
    assert not hidden & set(_read_account_columns("sam"))
    _save_account_columns(["code", "type"], "alex")
    assert _read_account_columns("alex") == ["type", "code"]
    assert not hidden & set(_read_account_columns("sam"))
    with pytest.raises(ValueError, match="column"):
        _save_account_columns(["pin"], "alex")


def test_category_columns_are_remembered_per_profile() -> None:
    assert _read_category_columns("sam") == ["type", "source", "count"]
    _save_category_columns(["source"], "alex")
    assert _read_category_columns("alex") == ["source"]
    assert _read_category_columns("sam") == ["type", "source", "count"]
    with pytest.raises(ValueError, match="Unknown table column"):
        _save_category_columns(["pin"], "alex")


def test_institution_columns_are_remembered_per_profile() -> None:
    assert _read_institution_columns("sam") == ["kind", "country", "source"]
    _save_institution_columns(["country"], "alex")
    assert _read_institution_columns("alex") == ["country"]
    assert _read_institution_columns("sam") == ["kind", "country", "source"]
    with pytest.raises(ValueError, match="column"):
        _save_institution_columns(["pin"], "alex")


def test_page_size_is_remembered_per_profile() -> None:
    assert _read_page_size("alex") == 10
    _save_page_size(50, "alex")
    assert _read_page_size("alex") == 50
    assert _read_page_size("sam") == 10
    with pytest.raises(ValueError, match="page size"):
        _save_page_size(7, "alex")


def test_notification_columns_are_remembered_per_profile() -> None:
    assert _read_notification_columns("sam") == ["type", "details", "status", "added"]
    _save_notification_columns(["added"], "alex")
    assert _read_notification_columns("alex") == ["added"]
    assert _read_notification_columns("sam") == ["type", "details", "status", "added"]
    with pytest.raises(ValueError, match="column"):
        _save_notification_columns(["pin"], "alex")


def test_profile_columns_are_remembered_per_profile() -> None:
    assert _read_profile_columns("sam") == ["type", "status"]
    _save_profile_columns(["status"], "alex")
    assert _read_profile_columns("alex") == ["status"]
    assert _read_profile_columns("sam") == ["type", "status"]
    with pytest.raises(ValueError, match="column"):
        _save_profile_columns(["pin"], "alex")


def test_accounts_scope_is_own_until_all_is_chosen() -> None:
    assert _get_accounts_scope("alex") == "own"
    _set_accounts_scope("all", "alex")
    assert _get_accounts_scope("alex") == "all"
    with pytest.raises(ValueError, match="Unknown accounts scope"):
        _set_accounts_scope("others", "alex")
