from __future__ import annotations

from typing import TYPE_CHECKING

import penzo

if TYPE_CHECKING:
    from pathlib import Path


def test_reports_a_healthy_installation(c: penzo.Client, folder: Path) -> None:
    found = penzo.diagnostics.run(folder)
    assert all(check.ok for check in found.checks)
    assert found.schema_version
    assert found.plan == "free"
    assert f"Penzo: {penzo.__version__}" in found.text
    assert str(folder) not in found.text


def test_creates_nothing_when_there_is_no_data(tmp_path: Path) -> None:
    folder = tmp_path / "missing"
    found = penzo.diagnostics.run(folder)
    assert not any(check.ok for check in found.checks)
    assert not folder.exists()


def test_lists_the_licences_of_dependencies() -> None:
    found = {each.name: each for each in penzo.diagnostics.licenses()}
    assert found["alembic"].license == "MIT"
    assert found["alembic"].text
    assert "penzo" not in found


def test_keeps_licence_files_that_are_named_after_a_library() -> None:
    found = {each.name: each for each in penzo.diagnostics.licenses()}
    assert "FreeType" in found["pypdfium2"].text
