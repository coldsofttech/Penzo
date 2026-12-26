"""The saved theme and the actions that reach it."""

import logging
from pathlib import Path

import pytest

from penzo_desktop._actions import _get_theme, _log_ui_error, _set_theme
from penzo_desktop._preferences import _preferences_file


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
