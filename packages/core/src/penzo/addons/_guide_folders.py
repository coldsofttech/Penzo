"""Where the user guide's folders are: the app's own, then those of licensed add-ons.

An add-on with a guide has a ``guides()`` method returning the folder of its Markdown files.
It raises when it is not licensed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__: list[str] = []

_OWN_SOURCE = "penzo"
"""The source name of the guide that the app itself brings."""

_own: list[Path] = []


def set_guides_folder(folder: Path | None) -> None:
    """Say where the app's own user guide is, ``None`` to remove it.

    Args:
        folder: A folder of Markdown topics, with its pictures under ``images``.
    """
    _own.clear()
    if folder is not None:
        _own.append(folder)


def _guide_folders(host: object | None) -> list[tuple[str, Path]]:
    """Return ``(source, folder)`` of the app's guide, then of each licensed add-on."""
    from pathlib import Path

    from ._discover import _load_addons

    found = [(_OWN_SOURCE, folder) for folder in _own]
    for addon in _load_addons(host):
        try:
            folder = Path(addon.guides())  # type: ignore[attr-defined]
            source = str(addon.license.kit.spec.id)  # type: ignore[attr-defined]
        except Exception:  # noqa: S112 - no guide, not licensed or broken: show nothing
            continue
        if source != _OWN_SOURCE and folder.is_dir():
            found.append((source, folder))
    return found
