import json
import re
import sys

import pytest
from typer.testing import CliRunner

import penzo_cli
from penzo_cli.cli import app, run

runner = CliRunner()

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def plain(text: str) -> str:
    """Remove color codes. Typer's help always colors output on GitHub Actions."""
    return ANSI.sub("", text)


def test_help_lists_commands_and_options() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    for text in ("info", "--version", "--verbose", "--quiet", "--no-color"):
        assert text in plain(result.output)


def test_version() -> None:
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert penzo_cli.__version__ in result.output


def test_verbose_and_quiet_conflict() -> None:
    result = runner.invoke(app, ["--verbose", "--quiet", "info"])

    assert result.exit_code == 2


def test_info_shows_version() -> None:
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert penzo_cli.__version__ in result.output


def test_no_color_flag_is_accepted() -> None:
    result = runner.invoke(app, ["--no-color", "info"])

    assert result.exit_code == 0
    assert penzo_cli.__version__ in result.output


def test_info_json() -> None:
    result = runner.invoke(app, ["info", "--json"])

    assert result.exit_code == 0
    assert json.loads(result.output)["version"] == penzo_cli.__version__


def test_quiet_from_environment() -> None:
    result = runner.invoke(app, ["info"], env={"PENZO_CLI_QUIET": "1", "PENZO_CLI_VERBOSE": "1"})

    assert result.exit_code == 2


def _boom() -> str:
    raise RuntimeError("boom")


def test_unexpected_error_is_short_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["penzo-cli", "info"])
    monkeypatch.setattr("penzo_cli.cli.platform.python_version", _boom)

    with pytest.raises(SystemExit) as exit_info:
        run()

    stderr = capsys.readouterr().err
    assert exit_info.value.code == 1
    assert "RuntimeError: boom" in stderr
    assert "--verbose" in stderr
    assert "Traceback" not in stderr


def test_unexpected_error_shows_traceback_with_verbose(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "argv", ["penzo-cli", "--verbose", "info"])
    monkeypatch.setattr("penzo_cli.cli.platform.python_version", _boom)

    with pytest.raises(SystemExit):
        run()

    assert "Traceback" in capsys.readouterr().err
