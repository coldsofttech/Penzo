"""Tests for the native window settings."""

from __future__ import annotations

import ctypes
from types import SimpleNamespace

import pytest

from penzo_desktop._window import _use_per_monitor_dpi


def test_asks_for_per_monitor_scaling(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[int | None] = []
    user32 = SimpleNamespace(
        SetProcessDpiAwarenessContext=lambda context: asked.append(context.value)
    )
    monkeypatch.setattr(ctypes, "windll", SimpleNamespace(user32=user32), raising=False)

    _use_per_monitor_dpi()

    assert asked == [ctypes.c_void_p(-4).value]


@pytest.mark.parametrize("windll", [None, SimpleNamespace(user32=SimpleNamespace())])
def test_does_nothing_where_windows_cannot(monkeypatch: pytest.MonkeyPatch, windll: object) -> None:
    monkeypatch.setattr(ctypes, "windll", windll, raising=False)

    _use_per_monitor_dpi()
