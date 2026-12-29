from __future__ import annotations

import subprocess
import sys
from datetime import date
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import inspect

import penzo
from penzo._db import _paths
from penzo._db._engine import _make_engine
from penzo._db._migrate import _upgrade

if TYPE_CHECKING:
    from pathlib import Path

    from alembic.config import Config


def test_concurrent_first_opens_all_succeed(tmp_path: Path) -> None:
    code = "import sys, penzo; penzo.client(sys.argv[1]).close()"
    command = [sys.executable, "-c", code, str(tmp_path / "p.db")]
    processes = [subprocess.Popen(command) for _ in range(6)]  # noqa: S603
    assert [process.wait(timeout=60) for process in processes] == [0] * 6


def test_failed_migration_leaves_nothing_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def _fail(cfg: Config, _revision: str) -> None:
        cfg.attributes["connection"].exec_driver_sql("CREATE TABLE half_done (x)")
        raise RuntimeError("boom")

    monkeypatch.setattr("alembic.command.upgrade", _fail)
    engine = _make_engine(tmp_path / "p.db")
    with pytest.raises(RuntimeError):
        _upgrade(engine)
    assert inspect(engine).get_table_names() == []
    engine.dispose()


@pytest.mark.parametrize("value", ["", "relative/folder"])
def test_unusable_data_folder_variable_is_ignored(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("LOCALAPPDATA", value)
    monkeypatch.setenv("XDG_DATA_HOME", value)
    assert _paths._default_data_dir().is_absolute()


def test_names_and_passwords_match_however_accents_were_typed(tmp_path: Path) -> None:
    with penzo.client(tmp_path) as client:
        client.families.create("Jos\u00e9", "caf\u00e9-password", "Admin", date(1990, 1, 1))
        client.families.login("Jose\u0301", "cafe\u0301-password").logout()
