"""``--activate-license``: install a licence file, for the Pro setup and scripts."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# The same ceiling as Penzo's own; a longer file is refused without reading all of it.
_MAX_BYTES = 64 * 1024


def _activate_license(path: str | Path, folder: Path | None = None) -> tuple[bool, str]:
    """Install the licence in the file and return whether it worked, with a message.

    Args:
        folder: The data folder to install it in, if not the usual one.
    """
    from penzo import client
    from penzo.licensing import LicenseError, NoAddonsError

    try:
        with open(path, "rb") as file:
            data = file.read(_MAX_BYTES + 1)
        if len(data) > _MAX_BYTES:
            return False, "That is not a licence file."
        token = data.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return False, "The licence file could not be read."
    try:
        with client(folder) as penzo:
            penzo.license.set(token)
    except (LicenseError, NoAddonsError) as exc:
        return False, str(exc)
    return True, "The licence is activated."
