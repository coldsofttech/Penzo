import io
import json
import subprocess
from typing import Any

import pytest

from penzo_desktop._errors import _UiUnavailableError
from penzo_desktop._remote import _serve, _tunnels


class FakeProcess:
    def __init__(self, stderr: str = "", running: bool = True) -> None:
        self.stderr = io.StringIO(stderr)
        self.running = running
        self.terminated = False

    def terminate(self) -> None:
        self.terminated = True
        self.running = False

    def wait(self, timeout: float) -> int:
        if self.running:
            raise subprocess.TimeoutExpired("tool", timeout)
        return 0

    def kill(self) -> None:
        self.running = False


def fake_tools(
    monkeypatch: pytest.MonkeyPatch, process: FakeProcess, state: str, https: bool = True
) -> None:
    status = {
        "Self": {"DNSName": "pc.example.ts.net."},
        "BackendState": state,
        "CertDomains": ["pc.example.ts.net"] if https else None,
    }
    monkeypatch.setattr("shutil.which", lambda name: name)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: process)
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess([], 0, stdout=json.dumps(status)),
    )


def test_cloudflared_address_is_read_from_its_messages(monkeypatch: pytest.MonkeyPatch) -> None:
    process = FakeProcess("see https://api.trycloudflare.com\n| https://a-b.trycloudflare.com |\n")
    fake_tools(monkeypatch, process, "Running")

    with _serve._tunnel("cloudflared", 1) as url:
        assert url == "https://a-b.trycloudflare.com"

    assert process.terminated


def test_cloudflared_without_an_address_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_tools(monkeypatch, FakeProcess("failed\n"), "Running")

    with pytest.raises(_UiUnavailableError):
        _tunnels._cloudflared(1)


def test_tailscale_gives_the_tailnet_address(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_tools(monkeypatch, FakeProcess(), "Running")

    assert _tunnels._tailscale(1)[0] == "https://pc.example.ts.net"


@pytest.mark.parametrize(("state", "running"), [("NeedsLogin", True), ("Running", False)])
def test_tailscale_problems_are_errors(
    monkeypatch: pytest.MonkeyPatch, state: str, running: bool
) -> None:
    fake_tools(monkeypatch, FakeProcess(running=running), state)

    with pytest.raises(_UiUnavailableError):
        _tunnels._tailscale(1)


def test_tailscale_without_https_says_how_to_enable_it(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_tools(monkeypatch, FakeProcess(), "Running", https=False)

    with pytest.raises(_UiUnavailableError, match="HTTPS Certificates"):
        _tunnels._tailscale(1)


def test_share_note_has_the_code_and_address() -> None:
    note = _serve._share_note("https://penzo.test", "ABCD2345")

    assert "ABCD2345" in note
    assert note.endswith("open https://penzo.test and enter: ABCD2345")


class FakeShell:
    port = 1234

    def __init__(self) -> None:
        from fastapi import FastAPI

        self.app = FastAPI()
        self.app.state.allowed_hosts = set()

    def run(self, on_ready: Any) -> None:
        on_ready(self)


def test_run_remote_allows_the_shared_address(monkeypatch: pytest.MonkeyPatch) -> None:
    from contextlib import nullcontext

    from penzo_desktop import _app

    shell = FakeShell()
    monkeypatch.setattr(_app, "_build_shell", lambda **options: shell)
    monkeypatch.setattr(_serve, "_tunnel", lambda *a: nullcontext("https://penzo.test"))
    ready: list[str] = []
    notes: list[str] = []

    _serve._run_remote("cloudflared", port=1, qr=True, on_ready=ready.append, note=notes.append)

    assert shell.app.state.allowed_hosts == {"penzo.test"}
    assert json.loads(ready[0])["url"] == "https://penzo.test"
    assert any("needs the pairing code" in text for text in notes)
