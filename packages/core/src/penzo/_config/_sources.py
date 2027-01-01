"""Reads the package's data files: from the compiled binary when built in, else from disk."""

from __future__ import annotations

from functools import cache
from pathlib import Path

__all__: list[str] = []

_ROOT = Path(__file__).parents[1]


@cache
def _embedded() -> dict[str, str] | None:
    """Return the files a compiled build holds, by their path in the package, or None."""
    import importlib

    try:
        module = importlib.import_module(f"{__package__}._data")
    except ModuleNotFoundError:
        return None
    files: dict[str, str] = module._FILES
    return files


def _read_file(path: Path) -> bytes | None:
    """Return the content of a data file, or None when there is no such file."""
    files = _embedded()
    if files is not None and path.is_relative_to(_ROOT):
        text = files.get(path.relative_to(_ROOT).as_posix())
        return None if text is None else text.encode("utf-8")
    return path.read_bytes() if path.is_file() else None


def _toml_files(folder: Path) -> list[Path]:
    """Return the TOML files in ``folder`` and the folders below it."""
    files = _embedded()
    if files is not None and folder.is_relative_to(_ROOT):
        return sorted(_ROOT / name for name in files if (_ROOT / name).is_relative_to(folder))
    return sorted(folder.rglob("*.toml"))
