from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__: list[str] = []


def _create_private_folder(folder: Path) -> None:
    """Create the folder for the owner only.

    On Windows it inherits the user profile's permissions instead: an owner-only folder made by an
    administrator run belongs to the Administrators group and locks the user out.
    """
    import os
    import sys

    os.makedirs(folder, mode=0o777 if sys.platform == "win32" else 0o700, exist_ok=True)


def _create_private_file(path: Path) -> None:
    """Create the file and its folder for the owner only, so data is never readable by others."""
    import contextlib
    import os

    _create_private_folder(path.parent)
    os.close(os.open(path, os.O_RDONLY | os.O_CREAT, 0o600))
    with contextlib.suppress(OSError):
        os.chmod(path, 0o600)
