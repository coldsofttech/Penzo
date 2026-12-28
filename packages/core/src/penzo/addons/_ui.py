"""The screens that installed add-ons bring with them.

An add-on with a screen has a ``ui()`` method returning its ``contract`` version, the ``folder``
of built files, its ``script``, its optional ``style`` and the ``slots`` it fills. It raises when
it is not licensed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__: list[str] = []

_CONTRACT = 1
"""The version of the UI contract this Penzo loads."""


@dataclass(frozen=True)
class _AddonUi:
    """The screen files of one licensed add-on."""

    name: str
    folder: Path
    script: str
    style: str
    slots: tuple[str, ...]


def _addon_ui(host: object | None) -> tuple[_AddonUi, ...]:
    """Return the screens of the licensed add-ons built for this version of Penzo."""
    from pathlib import Path

    from ._discover import _load_addons

    found = []
    for addon in _load_addons(host):
        try:
            spec = addon.ui()  # type: ignore[attr-defined]
            if spec["contract"] != _CONTRACT:
                continue
            ui = _AddonUi(
                name=str(addon.license.kit.spec.id),  # type: ignore[attr-defined]
                folder=Path(spec["folder"]),
                script=str(spec["script"]),
                style=str(spec.get("style", "")),
                slots=tuple(str(slot) for slot in spec["slots"]),
            )
        except Exception:  # noqa: S112 - no screen, not licensed or broken: show nothing
            continue
        if (ui.folder / ui.script).is_file():
            found.append(ui)
    return tuple(found)


def _addon_ui_file(host: object | None, name: str, path: str) -> Path | None:
    """Return a script or stylesheet of a licensed add-on's screen, or ``None``."""
    for ui in _addon_ui(host):
        if ui.name == name:
            folder = ui.folder.resolve()
            file = (folder / path).resolve()
            if file.is_relative_to(folder) and file.suffix in (".js", ".css") and file.is_file():
                return file
    return None
