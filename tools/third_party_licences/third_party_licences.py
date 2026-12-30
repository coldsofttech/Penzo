"""Write docs/THIRD_PARTY_LICENSES.md, or check that it lists every package the app ships.

    uv run python tools/third_party_licences/third_party_licences.py  # write it
    uv run python tools/third_party_licences/third_party_licences.py --check

The names come from the lockfiles, so checking needs nothing to be installed.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "docs" / "THIRD_PARTY_LICENSES.md"
UI = ROOT / "packages/desktop/src/penzo_desktop/ui"
_PACKAGES = ("penzo", "penzo-api", "penzo-desktop")
# Packages whose details name no licence.
_UNDECLARED = {"clr-loader": "MIT"}
# Distributions whose module has another name.
_MODULES = {"markdown-it-py": "markdown_it", "python-dotenv": "dotenv"}


def _python_names() -> list[str]:
    """Return every runtime dependency in uv.lock, for every operating system."""
    import tomllib

    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked: dict[str, list[dict]] = {}
    for package in lock["package"]:
        locked.setdefault(package["name"], []).append(package)
    seen: set[tuple[str, str | None]] = set()
    waiting: list[tuple[str, str | None]] = [(name, None) for name in _PACKAGES]
    while waiting:
        name, extra = waiting.pop()
        if (name, extra) in seen:
            continue
        seen.add((name, extra))
        for package in locked[name]:
            if extra is None:
                wanted = package.get("dependencies", [])
            else:
                wanted = package.get("optional-dependencies", {}).get(extra, [])
            for each in wanted:
                waiting.append((each["name"], None))
                waiting += [(each["name"], more) for more in each.get("extra", [])]
    return sorted({name for name, _ in seen} - set(_PACKAGES))


def _shipped_names() -> list[str]:
    """Return the dependencies the installer ships: those it does not exclude."""
    import tomllib

    build = ROOT / "packages/desktop/installer/build.toml"
    excluded = set(tomllib.loads(build.read_text(encoding="utf-8"))["freeze"]["excludes"])
    return [name for name in _python_names() if _MODULES.get(name, name) not in excluded]


def _npm_packages() -> dict[str, str]:
    sys.path.insert(0, str(ROOT / "packages/desktop/installer/pyinstaller"))
    from _freeze_npm import _npm_runtime

    return _npm_runtime(UI)


def _listed() -> dict[str, dict[str, str]]:
    """Return the licences already listed, by section and package name."""
    found: dict[str, dict[str, str]] = {}
    section = ""
    text = TARGET.read_text(encoding="utf-8") if TARGET.is_file() else ""
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:]
        elif line.startswith("| ") and section and not line.startswith(("| Package", "| ---")):
            name, licence = (cell.strip() for cell in line.strip("|").split("|"))
            found.setdefault(section, {})[name] = licence
    return found


def _python_licence(name: str, listed: str) -> str:
    """Return the licence of an installed package, else what is already listed."""
    from importlib.metadata import PackageNotFoundError, distribution

    from penzo.diagnostics._licenses import _license_name

    if name in _UNDECLARED:
        return _UNDECLARED[name]
    try:
        return _license_name(distribution(name)).replace("|", "/")
    except PackageNotFoundError:
        return listed


def _render(sections: dict[str, dict[str, str]]) -> str:
    lines = [
        "# Third-party licences",
        "",
        "The desktop app ships these packages. Generated from `tools/third_party_licences/`.",
        "The installer also ships their licence texts, in `lib/THIRD_PARTY_LICENSES.txt`.",
    ]
    for title, packages in sections.items():
        lines += ["", f"## {title}", "", "| Package | Licence |", "| --- | --- |"]
        lines += [f"| {name} | {licence} |" for name, licence in sorted(packages.items())]
    return "\n".join(lines) + "\n"


def _missing() -> list[str]:
    """Return what differs between the lockfiles and the list."""
    listed = _listed()
    wanted = {"Python": set(_shipped_names()), "npm": set(_npm_packages())}
    return [
        f"{title}: {name}"
        for title, names in wanted.items()
        for name in sorted(names ^ set(listed.get(title, {})))
    ]


def main(arguments: list[str]) -> int:
    if "--check" in arguments:
        differences = _missing()
        if differences:
            print("docs/THIRD_PARTY_LICENSES.md is out of date:", *differences, sep="\n")
        return 1 if differences else 0
    listed = _listed().get("Python", {})
    python = {n: _python_licence(n, listed.get(n, "Unknown")) for n in _shipped_names()}
    TARGET.write_text(
        _render({"Python": python, "npm": _npm_packages()}), encoding="utf-8", newline="\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
