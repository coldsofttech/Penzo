from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

import penzo

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from penzo.families import FamilySession


@pytest.fixture(autouse=True)
def _fast_kdf(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use the smallest safe Argon2id settings so tests stay quick."""
    from penzo._crypto._settings import _settings

    monkeypatch.setitem(_settings(), "time", 1)
    monkeypatch.setitem(_settings(), "memory_kib", 8 * 1024)
    monkeypatch.setitem(_settings(), "lanes", 1)
    monkeypatch.setitem(_settings(), "target_seconds", 0.0)


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    return tmp_path / "data"


@pytest.fixture
def c(folder: Path) -> Iterator[penzo.Client]:
    with penzo.client(folder) as client:
        yield client


@pytest.fixture
def session(c: penzo.Client) -> Iterator[FamilySession]:
    c.families.create("Smith", "password123456", "Admin", date(1990, 1, 1))
    with c.families.login("Smith", "password123456") as logged_in:
        yield logged_in


@pytest.fixture
def plan(monkeypatch: pytest.MonkeyPatch) -> dict[str, int | None]:
    """Stand in for an add-on; change the dict to change the plan."""
    limits: dict[str, int | None] = {"family": 1, "adult": 2, "junior": 1}

    class _Addon:
        def family_limit(self) -> int | None:
            return limits["family"]

        def profile_limit(self, profile_type: str) -> int | None:
            return limits[profile_type]

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])
    return limits
