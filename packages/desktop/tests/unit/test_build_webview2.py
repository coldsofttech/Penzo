"""The download and PowerShell are mocked: no network or signature check happens."""

from __future__ import annotations

import io
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import _build_paths
import _build_webview2


@pytest.fixture
def commands(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str]]:
    seen: list[dict[str, str]] = []
    monkeypatch.setattr("urllib.request.urlopen", lambda *_, **__: io.BytesIO(b"setup"))
    monkeypatch.setattr(_build_paths, "_tool", lambda name: name)
    monkeypatch.setattr(_build_paths, "_run", lambda *_, **kwargs: seen.append(kwargs["env"]))
    return seen


def test_downloads_and_verifies_the_bootstrapper(
    commands: list[dict[str, str]], tmp_path: Path
) -> None:
    target = _build_webview2._fetch_webview2(tmp_path / "work")

    assert target.read_bytes() == b"setup"
    assert commands[0]["PENZO_SIGNED_FILE"] == str(target)


def test_a_bad_signature_stops_the_build(
    commands: list[dict[str, str]], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def fail(*_: Any, **__: Any) -> None:
        raise subprocess.CalledProcessError(1, "powershell")

    monkeypatch.setattr(_build_paths, "_run", fail)

    with pytest.raises(SystemExit, match="not signed by Microsoft"):
        _build_webview2._fetch_webview2(tmp_path)

    assert not list(tmp_path.iterdir())
