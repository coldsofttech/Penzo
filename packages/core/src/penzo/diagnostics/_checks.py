"""Read-only health checks of the data folder. Nothing is created or changed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from ._models import DiagnosticsCheck

__all__: list[str] = []


def _check_folder(folder: Path) -> DiagnosticsCheck:
    from tempfile import TemporaryFile

    from ._models import DiagnosticsCheck

    if not folder.is_dir():
        return DiagnosticsCheck("data folder", False, "not created yet")
    try:
        with TemporaryFile(dir=folder):
            pass
    except OSError:
        return DiagnosticsCheck("data folder", False, "cannot be written to")
    return DiagnosticsCheck("data folder", True, "can be written to")


def _check_database(path: Path) -> tuple[DiagnosticsCheck, str | None]:
    """Return how the family index opens, and its schema version."""
    import sqlite3
    from contextlib import closing

    from ._models import DiagnosticsCheck

    if not path.is_file():
        return DiagnosticsCheck("database", False, "not created yet"), None
    try:
        with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True, timeout=5)) as db:
            intact = db.execute("PRAGMA quick_check").fetchone() == ("ok",)
            row = db.execute("SELECT version_num FROM alembic_version").fetchone()
    except sqlite3.Error:
        return DiagnosticsCheck("database", False, "cannot be read"), None
    detail = "opens and passes the integrity check" if intact else "failed the integrity check"
    return DiagnosticsCheck("database", intact, detail), row[0] if row else None
