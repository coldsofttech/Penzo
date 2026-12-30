import sys
from pathlib import Path

import pytest

from penzo_desktop import __main__ as ui_main
from penzo_desktop._addons_folder import _add_addons_folder


def test_activation_without_add_ons_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from penzo.licensing import Licensing, NoAddonsError

    def refuse(self: object, token: str) -> None:
        raise NoAddonsError("No add-ons are installed.")

    monkeypatch.setattr(Licensing, "set", refuse)
    monkeypatch.setattr("penzo.client", _FakeClient)
    licence = tmp_path / "licence.eclic"
    licence.write_text("key", encoding="utf-8")

    assert ui_main.main(["--activate-license", str(licence)]) == 1
    assert "No add-ons" in capsys.readouterr().err


def test_activation_installs_the_file_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    tokens: list[str] = []
    monkeypatch.setattr("penzo.client", lambda *_: _FakeClient(tokens))
    licence = tmp_path / "licence.eclic"
    licence.write_text("key", encoding="utf-8-sig")

    assert ui_main.main(["--activate-license", str(licence)]) == 0
    assert tokens == ["key"]
    assert "activated" in capsys.readouterr().out


@pytest.mark.parametrize("content", [None, b"\xff\xfe\x00", b"x" * 70_000])
def test_bad_licence_files_are_refused(tmp_path: Path, content: bytes | None) -> None:
    licence = tmp_path / "licence.eclic"
    if content is not None:
        licence.write_bytes(content)

    assert ui_main.main(["--activate-license", str(licence)]) == 1


def test_frozen_app_loads_the_add_ons_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "addons").mkdir()
    monkeypatch.setattr(sys, "path", [*sys.path])
    monkeypatch.setattr(sys, "executable", str(tmp_path / "penzo.exe"))
    _add_addons_folder()
    assert str(tmp_path.resolve() / "addons") not in sys.path

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    _add_addons_folder()
    assert sys.path[-1] == str(tmp_path.resolve() / "addons")


class _FakeClient:
    def __init__(self, tokens: list[str] | None = None) -> None:
        from penzo.licensing import Licensing

        self.license = Licensing.__new__(Licensing) if tokens is None else self
        self.tokens = tokens

    def set(self, token: str) -> None:
        assert self.tokens is not None
        self.tokens.append(token)

    def __enter__(self) -> "_FakeClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        return None
