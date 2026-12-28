from pathlib import Path
from typing import Any

import pytest

from penzo_desktop._preferences import _widgets, _window

PROFILE = "a1"


def test_widget_settings_are_kept_and_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_window, "_preferences_file", lambda: tmp_path / "preferences.json")
    spending = {"size": "full", "count": 3, "column": 2, "scope": "family", "hidden": True}
    spending["parts"] = "chart"
    balance = {"show": "top3", "excluded": ["a1"]}
    wanted = {"spending": spending, "balance": balance, "order": ["spending", "balance"]}

    _widgets._set_home_widgets(wanted, PROFILE)

    assert _widgets._get_home_widgets(PROFILE) == wanted
    unusable: tuple[dict[str, Any], ...] = (
        {"other": {}},
        {"order": ["spending", "spending"]},
        {"spending": {"count": 9}},
        {"spending": {"size": "huge"}},
        {"spending": {"parts": "none"}},
    )
    for bad in unusable:
        with pytest.raises(ValueError, match="widget"):
            _widgets._set_home_widgets(bad, PROFILE)


def test_the_notification_and_usage_widgets_are_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_window, "_preferences_file", lambda: tmp_path / "preferences.json")
    widgets = {"notifications": {"size": "wide"}, "usage": {"hidden": True}}

    _widgets._set_home_widgets(widgets, PROFILE)

    assert _widgets._get_home_widgets(PROFILE) == widgets


def test_the_list_widgets_keep_their_settings() -> None:
    wanted = {
        "accounts": {"sort": "name", "trend": True, "grouped": False, "excluded": ["a-1"]},
        "recent": {"count": 10, "account": "a-1", "scope": "own"},
        "transfers": {"routes": True, "size": "wide"},
    }

    _widgets._set_home_widgets(wanted, PROFILE)

    assert _widgets._get_home_widgets(PROFILE) == wanted
    for bad in ({"accounts": {"trend": 1}}, {"recent": {"account": "a b"}}):
        with pytest.raises(ValueError, match="Unknown widget setting"):
            _widgets._set_home_widgets(bad, PROFILE)
