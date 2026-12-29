import json
from pathlib import Path

import pytest

from penzo_desktop import __main__ as ui_main
from penzo_desktop import _app, _demo

_MINIMAL = {
    "family": "Test Family",
    "password": "test-password-123",
    "admin": {"name": "Alex", "age": 40},
}


def test_default_file_is_used_only_when_it_exists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    assert _demo._find_data_file(None) is None

    (tmp_path / ".demo-data.json").write_text("{}")

    assert _demo._find_data_file(None) == Path(".demo-data.json")


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("{", "not valid JSON"),
        ("[]", "must be an object"),
        (json.dumps({"family": "Test Family"}), "needs 'password', 'admin'"),
        (json.dumps({**_MINIMAL, "extra": 1}), "unknown field 'extra'"),
        (json.dumps({**_MINIMAL, "admin": {"name": "Alex", "age": True}}), "wrong type"),
        (json.dumps({**_MINIMAL, "members": ["Sam"]}), "a member must be an object"),
        (
            json.dumps(
                {
                    **_MINIMAL,
                    "admin": {
                        "name": "Alex",
                        "age": 40,
                        "accounts": [
                            {
                                "name": "A",
                                "type": "cash",
                                "currency": "GBP",
                                "transactions": [{"description": "x", "amount_minor": 1}],
                            }
                        ],
                    },
                }
            ),
            "either 'days_ago' or 'day_of_month'",
        ),
    ],
)
def test_bad_file_is_refused(tmp_path: Path, content: str, message: str) -> None:
    path = tmp_path / "data.json"
    path.write_text(content)

    with pytest.raises(_demo._DemoDataError, match=message):
        _demo._read_data_file(path)


def test_demo_data_without_a_file_starts_empty(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(_app, "_run_ui", lambda **_kwargs: None)

    assert ui_main.main(["--demo", "data"]) == 0
    assert "starting empty" in capsys.readouterr().err


def test_data_penzo_does_not_accept_is_reported(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    path = tmp_path / "data.json"
    path.write_text(json.dumps({**_MINIMAL, "members": [{"name": "S", "type": "x", "age": 1}]}))

    assert ui_main.main(["--demo", "data", "--data-file", str(path)]) == 1
    assert "Error: demo data:" in capsys.readouterr().err


def test_a_licence_that_cannot_be_read_is_reported(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    path = tmp_path / "data.json"
    path.write_text(json.dumps({**_MINIMAL, "license": "missing.lic"}))

    assert ui_main.main(["--demo", "data", "--data-file", str(path)]) == 1
    error = capsys.readouterr().err
    assert str(tmp_path / "missing.lic") in error
    assert "could not be read" in error


def test_data_file_needs_demo_data() -> None:
    with pytest.raises(SystemExit):
        ui_main.main(["--demo", "--data-file", "data.json"])
