#!/usr/bin/env python3
"""The names the installer files, scripts and workflows need, read from pyproject.toml.

Nothing here imports the project, so it runs before anything is installed (a workflow's first
step). Renaming the project means changing pyproject.toml and the code; the installer scripts and
the workflows follow.

What is read:

- ``[tool.installer]`` in the root pyproject.toml gives the command's ``[project.scripts]`` key and
  package name (``cli``), the window's package name (``ui``) and function (``ui-target``), the core
  distribution (``core``) and the API package (``api``); the optional ``publisher`` is the name
  shown in Add/Remove Programs and the file properties (the first author when it is not set)
- ``[tool.uv.workspace] members`` are the packages; each one's ``[project]`` has its description,
  authors, links and, for the command line, its ``[project.scripts]``
- ``__version__`` is read from the core package's ``__init__.py``
- the window's title is ``[general] title`` in ``<ui package>/_config/app.desktop.toml``
- the frontend lives in ``<ui package>/ui``

Usage in a workflow step: ``python installer/projectinfo.py github`` adds the values to
``GITHUB_ENV`` (``UI_DIR``, ``CLI_NAME``, ``UI_NAME``, ...); with no argument it prints them.
"""

import os
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class ProjectInfo:
    root: Path
    project: dict[str, Any]  # [project] of the command line's package
    ui_project: dict[str, Any]  # [project] of the window's package
    source_dirs: tuple[Path, ...]  # the src/ folder of every workspace package
    cli_script: str  # the command line executable and package name
    ui_script: str  # the window executable name
    cli_module: str  # module holding the Typer app, e.g. penzo_cli.cli
    entry_points: dict[str, str]  # executable name -> "module:function", the command and the window
    core_package: str
    cli_package: str
    ui_package: str
    api_package: str
    version: str
    title: str
    publisher: str  # shown in Add/Remove Programs and the file properties

    @property
    def ui_dir(self) -> Path:
        return _package_dir(self.source_dirs, self.ui_package) / "ui"

    @property
    def api_env_prefix(self) -> str:
        """Prefix of the API's settings: the package name upper-cased (PENZO_API_)."""
        return f"{self.api_package.upper()}_"

    def values(self) -> dict[str, str]:
        """The values workflows use, as environment variables."""
        return {
            "UI_DIR": self.ui_dir.relative_to(self.root).as_posix(),
            "CORE_PACKAGE": self.core_package,
            "CLI_PACKAGE": self.cli_package,
            "API_PACKAGE": self.api_package,
            "UI_PACKAGE": self.ui_package,
            "CLI_NAME": self.cli_script,
            "UI_NAME": self.ui_script,
            "CLI_MODULE": self.cli_module,
            "API_ENV_PREFIX": self.api_env_prefix,
            "APP_VERSION": self.version,
            "APP_TITLE": self.title,
        }


def _toml(path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _package_dir(source_dirs: tuple[Path, ...], package: str) -> Path:
    for source in source_dirs:
        if (source / package).is_dir():
            return source / package
    raise SystemExit(f"Package {package} is in none of the workspace's src folders.")


def _version(package_dir: Path) -> str:
    path = package_dir / "__init__.py"
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', path.read_text(encoding="utf-8"), re.M)
    if not match:
        raise SystemExit(f"__version__ not found in {path}")
    return match.group(1)


def load(root: Path = ROOT) -> ProjectInfo:
    data = _toml(root / "pyproject.toml")
    try:
        settings = data["tool"]["installer"]
        cli, ui, core = settings["cli"], settings["ui"], settings["core"]
        api, ui_target = settings["api"], settings["ui-target"]
        members = [root / member for member in data["tool"]["uv"]["workspace"]["members"]]
        projects = {p["name"]: p for p in (_toml(m / "pyproject.toml")["project"] for m in members)}
        project, ui_project = projects[cli], projects[ui]
        cli_target = project["scripts"][cli]
    except KeyError as missing:
        raise SystemExit(
            "pyproject.toml needs [tool.installer] cli, ui, ui-target, core and api, and cli and "
            f"ui must be workspace packages with the command in [project.scripts] ({missing} "
            "is missing)."
        ) from None

    source_dirs = tuple(member / "src" for member in members)
    core_package = core.replace("-", "_")
    ui_package = ui_target.split(":")[0].split(".")[0]
    config = _toml(_package_dir(source_dirs, ui_package) / "_config" / "app.desktop.toml")
    authors = project.get("authors") or [{}]
    return ProjectInfo(
        root=root,
        project=project,
        ui_project=ui_project,
        source_dirs=source_dirs,
        cli_script=cli,
        ui_script=ui,
        cli_module=cli_target.split(":")[0],
        entry_points={cli: cli_target, ui: ui_target},
        core_package=core_package,
        cli_package=cli_target.split(":")[0].split(".")[0],
        ui_package=ui_package,
        api_package=api,
        version=_version(_package_dir(source_dirs, core_package)),
        title=config["general"]["title"],
        publisher=settings.get("publisher") or authors[0].get("name", ""),
    )


def main() -> None:
    info = load()
    values = info.values()
    if sys.argv[1:] == ["github"]:
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env:
            env.write("".join(f"{key}={value}\n" for key, value in values.items()))
    sys.stdout.write("".join(f"{key}={value}\n" for key, value in values.items()))


if __name__ == "__main__":
    main()
