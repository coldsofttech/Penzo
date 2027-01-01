"""The window is mocked: Cornea's ``Shell`` is replaced, so no WebView2 is needed."""

import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import cornea
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from penzo_api import create_router

from penzo_desktop import __version__, _settings
from penzo_desktop import _app as ui_app
from penzo_desktop._actions import _ACTIONS
from penzo_desktop._errors import _UiUnavailableError


class FakeShell:
    """Records how the app wired Cornea, and what it was asked to run."""

    instances: list["FakeShell"] = []  # noqa: RUF012

    def __init__(self, source: Any, **options: Any) -> None:
        self.source = source
        self.options = options
        self.actions: dict[str, Any] = {}
        self.run_kwargs: dict[str, Any] | None = None
        FakeShell.instances.append(self)

    def action(self, name: str) -> Any:
        def register(function: Any) -> Any:
            self.actions[name] = function
            return function

        return register

    def run(self, **kwargs: Any) -> None:
        self.run_kwargs = kwargs


def _fake_platform(monkeypatch: pytest.MonkeyPatch, platform: str) -> None:
    """Change the platform the app sees, not the interpreter's: libraries load by the real one."""
    monkeypatch.setattr(ui_app, "sys", SimpleNamespace(platform=platform))


@pytest.fixture
def shell_on_windows(monkeypatch: pytest.MonkeyPatch) -> type[FakeShell]:
    FakeShell.instances = []
    _fake_platform(monkeypatch, "win32")
    monkeypatch.setattr(cornea, "Shell", FakeShell)
    return FakeShell


def test_other_systems_get_a_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_platform(monkeypatch, "linux")

    with pytest.raises(_UiUnavailableError, match="Windows"):
        ui_app._build_shell()


def test_missing_cornea_gets_a_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_platform(monkeypatch, "win32")
    monkeypatch.setitem(sys.modules, "cornea", None)

    with pytest.raises(_UiUnavailableError, match="cornea-shell"):
        ui_app._build_shell()


def test_static_mode_serves_the_bundled_frontend(shell_on_windows: type[FakeShell]) -> None:
    ui_app._build_shell()

    shell = shell_on_windows.instances[0]
    assert isinstance(shell.source, cornea.Static)
    assert shell.options["window"].title == _settings._TITLE
    assert shell.options["security"].csp == cornea.Security().csp
    assert shell.options["identity"].id == _settings._APP_ID


def test_dev_mode_starts_vite_through_cornea(shell_on_windows: type[FakeShell]) -> None:
    ui_app._build_shell(dev=True)

    shell = shell_on_windows.instances[0]
    assert isinstance(shell.source, cornea.Process)
    port = shell.source.url.rsplit(":", 1)[1]
    assert shell.source.url == f"http://{_settings._DEV_HOST}:{port}"
    assert isinstance(shell.source.command, str)
    assert shell.source.command.startswith(_settings._DEV_COMMAND)
    assert f"--port {port} --strictPort" in shell.source.command
    assert shell.source.mode == "proxy"
    assert shell.options["security"].csp == cornea.DEV_CSP


def test_window_uses_title_and_icon_when_the_icon_exists(
    shell_on_windows: type[FakeShell], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    icon = tmp_path / "icon.png"
    icon.write_bytes(b"png")
    monkeypatch.setattr(_settings, "_ICON", icon)

    ui_app._build_shell()

    window = shell_on_windows.instances[0].options["window"]
    assert (window.title, window.icon) == (_settings._TITLE, icon)


def test_window_has_no_icon_when_the_file_is_missing(
    shell_on_windows: type[FakeShell], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(_settings, "_ICON", tmp_path / "missing.png")

    ui_app._build_shell()

    assert shell_on_windows.instances[0].options["window"].icon is None


def test_version_comes_from_the_package() -> None:
    assert __version__ == _settings._VERSION


def test_no_window_means_no_window_object(shell_on_windows: type[FakeShell]) -> None:
    ui_app._build_shell(window=False)

    assert shell_on_windows.instances[0].options["window"] is None


def test_native_action_is_registered(shell_on_windows: type[FakeShell]) -> None:
    ui_app._build_shell()

    action = shell_on_windows.instances[0].actions["app_info"]
    assert set(shell_on_windows.instances[0].actions) == set(_ACTIONS)
    assert action() == {"name": _settings._TITLE, "version": _settings._VERSION}


def test_api_router_is_mounted_under_cornea_prefix() -> None:
    app = FastAPI()
    app.include_router(create_router(), prefix="/api")

    response = TestClient(app).get("/api/v1/avatars")

    assert "bird" in response.json()


def test_api_router_leaves_authentication_to_cornea(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PENZO_API_AUTH_MODE", "api_key")
    monkeypatch.setenv("PENZO_API_API_KEYS", '["s3cret"]')
    app = FastAPI()
    app.include_router(create_router(), prefix="/api")

    response = TestClient(app).get("/api/v1/whoami")

    assert response.status_code == 200
    assert response.json()["method"] == "cornea"


def test_run_without_callback_just_runs(shell_on_windows: type[FakeShell]) -> None:
    ui_app._run_ui()

    assert shell_on_windows.instances[0].run_kwargs == {}


def test_run_passes_the_ready_line_to_the_callback(shell_on_windows: type[FakeShell]) -> None:
    lines: list[str] = []

    ui_app._run_ui(window=False, on_ready=lines.append)

    on_ready = shell_on_windows.instances[0].run_kwargs["on_ready"]  # type: ignore[index]
    assert callable(on_ready)


@pytest.mark.parametrize("failing", [False, True])
def test_families_are_logged_out_when_the_window_closes(
    shell_on_windows: type[FakeShell], monkeypatch: pytest.MonkeyPatch, failing: bool
) -> None:
    logged_out: list[bool] = []
    monkeypatch.setattr(ui_app, "logout_all", lambda: logged_out.append(True))
    if failing:

        def _crash(self: FakeShell, **_kwargs: Any) -> None:
            raise RuntimeError("boom")

        monkeypatch.setattr(shell_on_windows, "run", _crash)
        with pytest.raises(RuntimeError):
            ui_app._run_ui()
    else:
        ui_app._run_ui()

    assert logged_out == [True]
