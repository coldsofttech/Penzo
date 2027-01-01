"""Only which files setup is told to sign: no certificate or signtool is used."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import _build_sign


def test_no_certificate_leaves_the_uninstaller_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIGN_PFX", raising=False)

    assert _build_sign._signing_flags() == {}


def test_a_certificate_signs_the_uninstaller_without_exposing_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SIGN_PFX", "certificate.pfx")
    monkeypatch.setenv("SIGN_PASSWORD", "secret")

    flags = _build_sign._signing_flags()

    assert flags == {"SIGN_PYTHON": sys.executable, "SIGN_SCRIPT": _build_sign.__file__}
