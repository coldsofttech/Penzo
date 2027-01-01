import json
import os
from pathlib import Path

import pytest

from penzo_desktop import __main__ as ui_main
from penzo_desktop import _app
from penzo_desktop._errors import _UiUnavailableError


class Recorder:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.calls: list[dict[str, object]] = []

    def __call__(self, **kwargs: object) -> None:
        self.calls.append(kwargs)
        if self.error:
            raise self.error


def test_defaults_open_a_window(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder = Recorder()
    monkeypatch.setattr(_app, "_run_ui", recorder)

    assert ui_main.main([]) == 0
    assert recorder.calls == [{"dev": False, "window": True, "on_ready": None}]


def test_options_are_passed_on(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder = Recorder()
    monkeypatch.setattr(_app, "_run_ui", recorder)

    ui_main.main(["--dev", "--no-window"])

    assert recorder.calls == [{"dev": True, "window": False, "on_ready": ui_main._show_ready}]


def test_ready_line_goes_to_stdout(capsys: pytest.CaptureFixture[str]) -> None:
    ui_main._show_ready('{"url": "http://127.0.0.1:1/?t=x"}')

    assert capsys.readouterr().out == '{"url": "http://127.0.0.1:1/?t=x"}\n'


def test_unavailable_ui_is_a_short_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(_app, "_run_ui", Recorder(_UiUnavailableError("needs Windows")))

    assert ui_main.main([]) == 1
    assert capsys.readouterr().err == "Error: needs Windows\n"


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        ui_main.main(["--version"])

    assert exit_info.value.code == 0
    assert capsys.readouterr().out.startswith("penzo-desktop ")


def test_browser_is_another_name_for_no_window(monkeypatch: pytest.MonkeyPatch) -> None:
    recorder = Recorder()
    monkeypatch.setattr(_app, "_run_ui", recorder)

    ui_main.main(["--browser"])

    assert recorder.calls == [{"dev": False, "window": False, "on_ready": ui_main._show_ready}]


@pytest.mark.parametrize(("options", "seeded"), [(["--demo"], False), (["--demo", "data"], True)])
def test_demo_runs_in_a_temporary_folder(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    options: list[str],
    seeded: bool,
) -> None:
    data = {"family": "Test Family", "password": "test-password-123"}
    admin = {"name": "Alex", "age": 40}
    (tmp_path / ".demo-data.json").write_text(json.dumps({**data, "admin": admin}))
    monkeypatch.chdir(tmp_path)
    folders: list[Path] = []

    def _run(**_kwargs: object) -> None:
        folders.append(Path(os.environ["PENZO_API_DATA_DIR"]))
        assert (folders[0] / "penzo.db").exists() is seeded

    monkeypatch.setattr(_app, "_run_ui", _run)
    own = os.environ["PENZO_API_DATA_DIR"]

    assert ui_main.main(options) == 0
    assert not folders[0].exists()
    assert os.environ["PENZO_API_DATA_DIR"] == own
    shown = capsys.readouterr().err
    assert ("Demo sign-in" in shown) is seeded
    assert data["password"] not in shown


def test_help_exits_0() -> None:
    with pytest.raises(SystemExit) as exit_info:
        ui_main.main(["--help"])

    assert exit_info.value.code == 0


@pytest.mark.parametrize(
    "options", [["--unknown"], ["--activate-license"], ["--data-file", "sample.json"]]
)
def test_wrong_options_exit_2(options: list[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        ui_main.main(options)

    assert exit_info.value.code == 2


def test_unusable_demo_data_exits_1(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    recorder = Recorder()
    monkeypatch.setattr(_app, "_run_ui", recorder)
    data_file = tmp_path / "sample.json"
    data_file.write_text("not json")

    assert ui_main.main(["--demo", "data", "--data-file", str(data_file)]) == 1
    assert recorder.calls == []
    assert capsys.readouterr().err.startswith("Error: ")
