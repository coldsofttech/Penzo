from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import pytest

from penzo_addon_api import JsonSettings, Licensing


class _Source:
    def __init__(
        self,
        path: Path,
        *,
        revoked: list[str] | frozenset[str] = frozenset(),
        enabled: bool = True,
        now: datetime | None = None,
        error: Exception | None = None,
    ) -> None:
        self.settings_path = path
        self._revoked = revoked
        self._enabled = enabled
        self._now = now
        self._error = error

    def _check(self) -> None:
        if self._error is not None:
            raise self._error

    def revoked_license_ids(self) -> frozenset[str]:
        self._check()
        # A source may hand back a list at run time; one test checks that Licensing converts it.
        return cast("frozenset[str]", self._revoked)

    def features_enabled(self) -> bool:
        self._check()
        return self._enabled

    def trusted_now(self) -> datetime | None:
        self._check()
        return self._now


def test_no_source_is_free(tmp_path: Path) -> None:
    lic = Licensing(None)
    assert lic.settings() is not None
    lic.settings().set("k", "v")
    assert lic.settings().get("k", "d") == "d"
    assert lic.revoked_license_ids() == frozenset()
    assert lic.enabled() is True
    assert lic.trusted_now() is None


def test_settings_use_the_source_path(tmp_path: Path) -> None:
    path = tmp_path / "s.json"
    lic = Licensing(_Source(path))
    settings = lic.settings()
    assert isinstance(settings, JsonSettings)
    settings.set("k", "v")
    assert settings.get("k", "d") == "v"
    assert path.exists()


def test_revoked_ids_are_a_frozenset(tmp_path: Path) -> None:
    lic = Licensing(_Source(tmp_path / "s.json", revoked=["a", "b", "a"]))
    result = lic.revoked_license_ids()
    assert isinstance(result, frozenset)
    assert result == frozenset({"a", "b"})


@pytest.mark.parametrize("enabled", [True, False])
def test_enabled(tmp_path: Path, enabled: bool) -> None:
    lic = Licensing(_Source(tmp_path / "s.json", enabled=enabled))
    assert lic.enabled() is enabled


def test_trusted_now(tmp_path: Path) -> None:
    now = datetime(2030, 1, 1, tzinfo=UTC)
    lic = Licensing(_Source(tmp_path / "s.json", now=now))
    assert lic.trusted_now() == now
    lic = Licensing(_Source(tmp_path / "s.json", now=None))
    assert lic.trusted_now() is None


@pytest.mark.parametrize("name", ["revoked_license_ids", "enabled", "trusted_now"])
def test_error_propagation(tmp_path: Path, name: str) -> None:
    lic = Licensing(_Source(tmp_path / "s.json", error=RuntimeError("boom")))
    with pytest.raises(RuntimeError, match="boom"):
        getattr(lic, name)()
