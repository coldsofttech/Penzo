"""The data files of the frozen app: ours, compiled third-party sources and licences."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    _Entry = tuple[str, str, str]


def _package_data(compiled: Iterable[str]) -> list[tuple[str, str]]:
    """Return ``(source, folder)`` for the files the compiled packages read from disk.

    That is everything a wheel holds in its package folder except the type stubs and the binary:
    settings, templates, migrations and the front end.
    """
    from importlib import metadata

    found = []
    for name in compiled:
        package = name.replace("-", "_")
        for file in metadata.distribution(name).files or []:
            if file.parts[0] != package or len(file.parts) < 2:
                continue
            if file.suffix in {".pyi", ".pyc", ".pyd"} or file.name == "py.typed":
                continue
            found.append((str(file.locate()), str(Path(*file.parts[:-1]))))
    return found


def _compile_sources(entries: Iterable[_Entry], folders: Iterable[str], work: Path) -> list[_Entry]:
    """Ship the ``.py`` data files of ``folders`` (paths under ``lib/``) as ``.pyc`` files.

    A ``.pyc`` where its source was is imported without the source. It does not check the source's
    timestamp, and records its place in ``lib/``, not the build machine's folders.
    """
    import py_compile

    prefixes = tuple(f"{folder.strip('/')}/" for folder in folders)
    converted = []
    for entry in entries:
        dest = entry[0].replace("\\", "/")
        if not (dest.endswith(".py") and dest.startswith(prefixes)):
            converted.append(entry)
            continue
        target = work / "pyc" / f"{dest}c"
        target.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(
            entry[1],
            cfile=str(target),
            dfile=dest,
            doraise=True,
            invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH,
        )
        converted.append((f"{dest}c", str(target), entry[2]))
    return converted


def _without_dist_info(entries: Iterable[_Entry]) -> list[_Entry]:
    """Drop the ``*.dist-info`` folders, which are not read at run time."""
    return [entry for entry in entries if ".dist-info/" not in entry[0].replace("\\", "/")]


def _third_party_licences(entries: Iterable[_Entry], work: Path, ui: Path) -> _Entry:
    """Write one file with the licence texts, to ship in ``lib/``.

    It covers the ``*.dist-info`` folders that are bundled, every other package Penzo depends on,
    whose code is bundled without one, and the npm packages of the front end in ``ui``.
    """
    import re

    from _freeze_npm import _npm_licence_texts
    from penzo.diagnostics import licenses
    from penzo.diagnostics._licenses import _is_license_file

    found: dict[str, dict[str, Path]] = {}
    for entry in entries:
        dest = entry[0].replace("\\", "/")
        folder, _, name = dest.partition(".dist-info/")
        if not name or not folder or "/" in folder:
            continue
        found.setdefault(folder, {})[name] = Path(entry[1])
    rule = "=" * 78
    parts = ["Third-party software in this folder, with its licences.\n"]
    for folder, items in sorted(found.items()):
        parts.append(f"\n{rule}\n{folder}\n{rule}\n")
        wanted = [
            (name, path)
            for name, path in sorted(items.items())
            if _is_license_file((f"{folder}.dist-info", *name.split("/")))
        ]
        for name, path in wanted or [each for each in items.items() if each[0] == "METADATA"]:
            text = path.read_text(encoding="utf-8", errors="replace")
            parts.append(f"\n--- {name} ---\n{text}")
    bundled = {re.sub(r"[._-]+", "-", folder.rsplit("-", 1)[0]).lower() for folder in found}
    for each in licenses():
        if each.name not in bundled:
            text = each.text or f"Licence: {each.license}\n"
            parts.append(f"\n{rule}\n{each.name}-{each.version}\n{rule}\n\n{text}")
    parts += _npm_licence_texts(ui)
    work.mkdir(parents=True, exist_ok=True)
    target = work / "THIRD_PARTY_LICENSES.txt"
    target.write_text("".join(parts), encoding="utf-8")
    return (target.name, str(target), "DATA")
