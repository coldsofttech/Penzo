"""The committed list of third-party licences matches the lockfiles."""

import runpy
from pathlib import Path

_TOOL = Path(__file__).parents[4] / "tools" / "third_party_licences" / "third_party_licences.py"


def test_lists_every_runtime_dependency() -> None:
    assert runpy.run_path(str(_TOOL))["main"](["--check"]) == 0
