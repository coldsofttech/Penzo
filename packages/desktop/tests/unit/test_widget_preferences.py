import pytest

from penzo_desktop._preferences import _widgets, _window

PROFILE = "a1"


def test_widget_settings_are_kept_and_checked(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(_window, "_preferences_file", lambda: tmp_path / "preferences.json")
    spending = {"size": "full", "count": 3, "column": 2, "scope": "family", "hidden": True}
    spending["parts"] = "chart"
    balance = {"show": "top3", "excluded": ["a1"]}
    wanted = {"spending": spending, "balance": balance, "order": ["spending", "balance"]}

    _widgets._set_home_widgets(wanted, PROFILE)

    assert _widgets._get_home_widgets(PROFILE) == wanted
    unusable = (
        {"other": {}},
        {"order": ["spending", "spending"]},
        {"spending": {"count": 9}},
        {"spending": {"size": "huge"}},
        {"spending": {"parts": "none"}},
    )
    for bad in unusable:
        with pytest.raises(ValueError, match="widget"):
            _widgets._set_home_widgets(bad, PROFILE)


def test_the_notification_and_usage_widgets_are_kept(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(_window, "_preferences_file", lambda: tmp_path / "preferences.json")
    widgets = {"notifications": {"size": "wide"}, "usage": {"hidden": True}}

    _widgets._set_home_widgets(widgets, PROFILE)

    assert _widgets._get_home_widgets(PROFILE) == widgets
