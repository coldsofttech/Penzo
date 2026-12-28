from __future__ import annotations

import hashlib
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from penzo.licensing import LicenseError, NoAddonsError

if TYPE_CHECKING:
    from pathlib import Path

    import penzo


class _AddonLicenseError(Exception):
    pass


class _License:
    """Stand in for an add-on's licence, which only takes the token "good"."""

    def __init__(self) -> None:
        self.token: str | None = None
        self.kit = SimpleNamespace(spec=SimpleNamespace(id="families", label="Families"))

    def install(self, token: str) -> None:
        if token != "good":  # noqa: S105 - the stand-in's only accepted token
            raise _AddonLicenseError("Not for this device.")
        self.token = token

    def remove(self) -> None:
        self.token = None

    def allowed(self) -> bool:
        return self.token is not None

    def check(self) -> SimpleNamespace:
        kind = None if self.token is None else "trial"
        status = SimpleNamespace(value="ok")
        return SimpleNamespace(kind=kind, status=status, detail="", valid_until=None)


@pytest.fixture
def addon(monkeypatch: pytest.MonkeyPatch) -> None:
    licensed = SimpleNamespace(license=_License())
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [licensed])


@pytest.mark.usefixtures("addon")
def test_installs_and_removes_a_licence(c: penzo.Client) -> None:
    installed = c.license.set("  good\n")
    assert (installed.active, installed.type) == (True, "trial")
    assert installed.features[0].unlocked
    assert c.license.remove().type is None


@pytest.mark.usefixtures("addon")
@pytest.mark.parametrize("token", ["bad", "  ", "x" * 70_000])
def test_refuses_a_licence(c: penzo.Client, token: str) -> None:
    with pytest.raises(LicenseError):
        c.license.set(token)
    assert c.license.status().type is None


def test_without_addons(c: penzo.Client, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [])
    assert not c.license.status().addons_installed
    with pytest.raises(NoAddonsError):
        c.license.set("good")


def test_request_carries_the_device_id(c: penzo.Client, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [])
    monkeypatch.setattr("penzo.licensing._device._machine_id", lambda: "machine-1")
    request = c.license.request("trial")
    # The licensing runtime computes the same, or it would refuse the licence.
    assert request.device_id == hashlib.sha256(b"penzo-device-v1:machine-1").hexdigest()
    assert request.device_id in request.message
    assert request.subject == "Penzo Trial licence request"
    with pytest.raises(LicenseError):
        c.license.request("free")


def test_keeps_an_id_without_a_machine_id(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from penzo.licensing._device import _device_hash

    monkeypatch.setattr("penzo.licensing._device._machine_id", lambda: None)
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    assert _device_hash() == _device_hash()
    assert (tmp_path / ".penzo" / "device-id").is_file()


@pytest.mark.usefixtures("addon")
def test_a_broken_addon_unlocks_nothing(c: penzo.Client, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(_License, "check", lambda _self: 1 / 0)
    found = c.license.status()
    assert (found.addons_installed, found.active, found.features) == (True, False, ())


def test_host_gives_the_license_check_a_current_time(tmp_path: Path) -> None:
    from datetime import UTC, datetime

    from penzo._client._host import _host_for

    before = datetime.now(UTC)

    assert before <= _host_for(tmp_path).trusted_now() <= datetime.now(UTC)


def test_plans_count_what_an_addon_adds(c: penzo.Client, monkeypatch: pytest.MonkeyPatch) -> None:
    class _Addon:
        def institutions(self) -> list[dict[str, str]]:
            return [{"key": "another_bank"}]

        def category_rules(self) -> list[dict[str, str]]:
            return [{}, {}]

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda host: [_Addon()])
    content = c.license.plans()["content"]
    assert content["institutions"] == {"free": 15, "pro": 16}
    assert content["rules"]["pro"] == content["rules"]["free"] + 2
    assert content["icons"]["pro"] is None
