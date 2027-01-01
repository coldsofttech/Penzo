"""Turns a package's data files into a module while it is compiled, so they are part of its binary.

The installed app then holds no data file that could be edited, such as the plan limits. A source
checkout has no such module and reads the files, so the module is removed after the build: left
behind, it would hide later edits to them.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def embedded_data(root: Path, pattern: str, module: Path) -> Iterator[None]:
    """Write the text of the files matching ``pattern`` under ``root`` to ``module``.

    The module holds them in ``_FILES``, keyed by their path from ``root``.
    """
    files = {
        path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted(root.glob(pattern))
    }
    if not files:
        raise SystemExit(f"No data files match {pattern} under {root}.")
    text = f"# Written by setup.py. Do not edit.\n_FILES = {files!r}\n"
    module.write_text(text, encoding="utf-8")
    try:
        yield
    finally:
        module.unlink()
