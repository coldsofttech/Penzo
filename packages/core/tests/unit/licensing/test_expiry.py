from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable

    import penzo


@pytest.fixture
def licence(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Install a stand-in licence ending in ``days``."""

    def _install(days: int, status: str = "ok") -> None:
        found = SimpleNamespace(
            kind="pro",
            status=SimpleNamespace(value=status),
            detail="",
            valid_until=datetime.now(UTC) + timedelta(days=days),
        )
        stand_in = SimpleNamespace(
            kit=SimpleNamespace(spec=SimpleNamespace(id="families", label="Families")),
            allowed=lambda: status == "ok",
            check=lambda: found,
        )
        addon = SimpleNamespace(license=stand_in)
        monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [addon])

    return _install


@pytest.mark.parametrize(("days", "notice"), [(45, None), (30, 30), (8, 30), (7, 7), (0, 0)])
def test_notice_follows_the_thresholds(
    c: penzo.Client, licence: Callable[..., None], days: int, notice: int | None
) -> None:
    licence(days)
    found = c.license.status()
    assert (found.days_left, found.notice) == (days, notice)


def test_an_expired_licence_has_no_days_left(c: penzo.Client, licence: Callable[..., None]) -> None:
    licence(-3, "expired")
    found = c.license.status()
    assert (found.days_left, found.notice) == (0, 0)


def test_a_closed_notice_returns_at_the_next_threshold(
    c: penzo.Client, licence: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    licence(20)
    assert c.license.dismiss_notice().notice is None
    assert c.license.status().notice is None
    # The same licence, later: only the count of days changes.
    monkeypatch.setattr("penzo.licensing._expiry._days_left", lambda _expires: 6)
    assert c.license.status().notice == 7
