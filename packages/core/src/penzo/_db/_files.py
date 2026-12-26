from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__: list[str] = []


def _create_private_file(path: Path) -> None:
    """Create the file and its folder for the owner only, so data is never readable by others."""
    import contextlib
    import os

    os.makedirs(path.parent, mode=0o700, exist_ok=True)
    os.close(os.open(path, os.O_RDONLY | os.O_CREAT, 0o600))
    with contextlib.suppress(OSError):
        os.chmod(path, 0o600)
