from __future__ import annotations

import tomllib
from pathlib import Path

import penzo_addon_api


def test_project_declares_no_runtime_dependencies() -> None:
    project = Path(__file__).parents[2] / "pyproject.toml"

    assert tomllib.loads(project.read_text(encoding="utf-8"))["project"]["dependencies"] == []


def test_public_names_exist() -> None:
    for name in penzo_addon_api.__all__:
        assert hasattr(penzo_addon_api, name)
