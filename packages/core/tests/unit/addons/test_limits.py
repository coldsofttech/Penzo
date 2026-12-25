from __future__ import annotations

import logging
from typing import TYPE_CHECKING
from unittest.mock import Mock

from penzo.addons._limits import _family_limit

if TYPE_CHECKING:
    import pytest


def test_family_limit_no_addons(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that family limit returns 1 when no addons are present."""
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [])
    assert _family_limit(None) == 1


def test_family_limit_none_returned(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that family limit returns None when an addon returns None."""
    mock_addon = Mock()
    mock_addon.family_limit.return_value = None
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [mock_addon])
    assert _family_limit(None) is None


def test_family_limit_single_value(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that family limit returns the value from a single addon."""
    mock_addon = Mock()
    mock_addon.family_limit.return_value = 5
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [mock_addon])
    assert _family_limit(None) == 5


def test_family_limit_multiple_values(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that family limit returns the maximum of multiple addon values."""
    mock_addon1 = Mock()
    mock_addon1.family_limit.return_value = 3
    mock_addon2 = Mock()
    mock_addon2.family_limit.return_value = 7
    monkeypatch.setattr(
        "penzo.addons._discover._load_addons", lambda _host: [mock_addon1, mock_addon2]
    )
    assert _family_limit(None) == 7


def test_family_limit_runtime_error_ignored(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that an addon raising RuntimeError is ignored and doesn't affect result."""
    mock_addon1 = Mock()
    mock_addon1.family_limit.return_value = 5
    mock_addon2 = Mock()
    mock_addon2.family_limit.side_effect = RuntimeError("test error")
    monkeypatch.setattr(
        "penzo.addons._discover._load_addons", lambda _host: [mock_addon1, mock_addon2]
    )
    with caplog.at_level(logging.WARNING):
        assert _family_limit(None) == 5
    assert "Addon Mock raised during family_limit()" in caplog.text


def test_family_limit_invalid_values_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that invalid values (bool, 0, -2, str) are ignored."""
    mock_addon1 = Mock()
    mock_addon1.family_limit.return_value = True
    mock_addon2 = Mock()
    mock_addon2.family_limit.return_value = 0
    mock_addon3 = Mock()
    mock_addon3.family_limit.return_value = -2
    mock_addon4 = Mock()
    mock_addon4.family_limit.return_value = "x"
    monkeypatch.setattr(
        "penzo.addons._discover._load_addons",
        lambda _host: [mock_addon1, mock_addon2, mock_addon3, mock_addon4],
    )
    assert _family_limit(None) == 1


def test_family_limit_none_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that None from any addon makes the result None."""
    mock_addon1 = Mock()
    mock_addon1.family_limit.return_value = 5
    mock_addon2 = Mock()
    mock_addon2.family_limit.return_value = None
    monkeypatch.setattr(
        "penzo.addons._discover._load_addons", lambda _host: [mock_addon1, mock_addon2]
    )
    assert _family_limit(None) is None


def test_load_addons_entry_point_success(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test that a valid entry point loads correctly."""
    entry_point = Mock()
    entry_point.name = "test_addon"
    addon_class = Mock()
    addon_instance = Mock()
    addon_class.return_value = addon_instance
    entry_point.load.return_value = addon_class

    monkeypatch.setattr("importlib.metadata.entry_points", lambda group: [entry_point])
    from penzo.addons._discover import _load_addons

    result = _load_addons(None)
    assert result == [addon_instance]
    entry_point.load.assert_called_once()


def test_load_addons_entry_point_failure(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that a failing entry point is skipped and logged."""
    entry_point = Mock()
    entry_point.name = "bad_addon"
    entry_point.load.side_effect = ImportError("Failed to load")

    monkeypatch.setattr("importlib.metadata.entry_points", lambda group: [entry_point])
    from penzo.addons._discover import _load_addons

    with caplog.at_level(logging.WARNING):
        result = _load_addons(None)
    assert result == []
    assert "Failed to load add-on from entry point bad_addon" in caplog.text
