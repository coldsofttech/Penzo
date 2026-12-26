import subprocess
import sys
from pathlib import Path

import penzo_cli


def _run(*command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


def test_module_entrypoint() -> None:
    result = _run(sys.executable, "-m", "penzo_cli", "--version")

    assert result.returncode == 0
    assert penzo_cli.__version__ in result.stdout


def test_console_script() -> None:
    script = Path(sys.executable).parent / (
        "penzo-cli.exe" if sys.platform == "win32" else "penzo-cli"
    )

    result = _run(str(script), "info")

    assert result.returncode == 0
    assert penzo_cli.__version__ in result.stdout


def test_errors_go_to_stderr() -> None:
    result = _run(sys.executable, "-m", "penzo_cli", "nope")

    assert result.returncode == 2
    assert "nope" in result.stderr
    assert result.stdout == ""
