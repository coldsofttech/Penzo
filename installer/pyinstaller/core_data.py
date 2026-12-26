"""The core library's files that are read from disk, which PyInstaller cannot find by itself."""

from typing import Any

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# Alembic runs the migration scripts from their folders, so their sources ship as files.
_FILES = ["_db/_migrations/**", "_db/_vault_migrations/**", "_config/*.toml"]
# Imported only by those scripts, which the analysis does not read.
_LIBRARIES = ["alembic", "sqlalchemy.dialects.sqlite"]


def collect(collected: Any, core_package: str) -> None:
    """Add the files and hidden imports to ``collected`` (common.Collected)."""
    collected.datas.extend(
        item
        for item in collect_data_files(core_package, include_py_files=True, includes=_FILES)
        if "__pycache__" not in item[0]
    )
    for library in _LIBRARIES:
        collected.hiddenimports.extend(collect_submodules(library))
