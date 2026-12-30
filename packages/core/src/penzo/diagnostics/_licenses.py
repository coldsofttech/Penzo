"""The licences of the packages Penzo depends on, read from what is installed."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from importlib.metadata import Distribution

    from ._models import ThirdPartyLicense

__all__ = ["licenses"]


def licenses() -> tuple[ThirdPartyLicense, ...]:
    """Return every installed third-party package Penzo depends on, sorted by name.

    A frozen app carries no package details, so this is empty there; the installer ships
    ``THIRD_PARTY_LICENSES.txt`` instead.
    """
    from ._models import ThirdPartyLicense

    own = _setting("own_packages")
    found = [
        ThirdPartyLicense(name, dist.version, _license_name(dist), _license_text(dist))
        for name, dist in _dependencies().items()
        if name not in own
    ]
    return tuple(sorted(found, key=lambda each: each.name))


def _dependencies() -> dict[str, Distribution]:
    """Walk the requirements of the installed Penzo packages, without their extras."""
    import re
    from importlib.metadata import PackageNotFoundError, distribution

    found: dict[str, Distribution] = {}
    waiting = list(_setting("own_packages"))
    while waiting:
        name = waiting.pop()
        if name in found:
            continue
        try:
            found[name] = distribution(name)
        except PackageNotFoundError:
            continue  # not installed here, such as a package for another system
        for requirement in found[name].requires or []:
            if "extra ==" not in requirement:
                match = re.match(r"[A-Za-z0-9._-]+", requirement)
                if match:
                    waiting.append(re.sub(r"[._-]+", "-", match.group()).lower())
    return found


def _setting(name: str) -> tuple[str, ...]:
    from penzo._config._files import _SETTINGS_FILE
    from penzo._config._loader import _load_table

    return tuple(_load_table(_SETTINGS_FILE, "diagnostics")[name])


def _is_license_file(parts: tuple[str, ...]) -> bool:
    """Tell whether a file of a package's details holds licence text.

    ``licenses/`` may name its files after anything, such as ``freetype.txt``.
    """
    for index, part in enumerate(parts):
        if part.endswith(".dist-info") and (inside := parts[index + 1 :]):
            prefixes = _setting("license_files")
            return inside[0] == "licenses" or inside[-1].upper().startswith(prefixes)
    return False


def _license_name(dist: Distribution) -> str:
    details = dist.metadata
    if "License-Expression" in details:
        return str(details["License-Expression"])
    for classifier in details.get_all("Classifier") or []:
        if classifier.startswith("License ::"):
            return str(classifier).rsplit("::", 1)[-1].strip()
    declared = (str(details["License"]) if "License" in details else "").strip()
    return declared.splitlines()[0] if declared else "Unknown"


def _license_text(dist: Distribution) -> str:
    from pathlib import Path

    texts = []
    for file in dist.files or []:
        if _is_license_file(file.parts):
            try:
                texts.append(Path(str(file.locate())).read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    return "\n".join(texts)
