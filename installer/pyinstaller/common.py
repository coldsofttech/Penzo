"""Shared by cli.spec and ui.spec: where names, version, icon and dependencies come from.

Names, version and icon come from one place each (see installer/projectinfo.py), so renaming the
project needs no edit here:

- executable names: the ``[tool.installer]`` in ``pyproject.toml`` (the entry scripts are
  generated from their targets)
- version and title: the core's ``__version__`` and the window's ``app.desktop.toml``
- icon: the ``.ico`` in ``brand/light``
- description: ``[project]`` of each package; publisher: ``[tool.installer]`` (or the author)
"""

import importlib.util
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from PyInstaller.building.api import EXE, PYZ
from PyInstaller.building.build_main import Analysis
from PyInstaller.config import CONF
from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
    collect_submodules,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core_data
import projectinfo
import version_info

INFO = projectinfo.load()
REPO_ROOT = INFO.root
UI_DIR = INFO.ui_dir
ICON_SOURCE = next(iter(sorted((REPO_ROOT / "brand" / "light").glob("*.ico"))), None)

PROJECT = INFO.project
SCRIPTS: dict[str, str] = INFO.entry_points  # executable name -> "module:function"
CLI_SCRIPT, UI_SCRIPT = INFO.cli_script, INFO.ui_script
WINDOWS = sys.platform == "win32"

# Not part of any program.
EXCLUDES = [
    "tkinter",
    "pytest",
    "_pytest",
    "mypy",
    "mypyc",
    "hypothesis",
    "setuptools",
    "pkg_resources",
]
# The only .dist-info folders the executables keep. keyring finds its Windows backend in its own
# entry points; the project's own metadata is read for its version. Libraries that read their own
# metadata (websockets, click, Cornea diagnostics) cope without it.
KEEP_DIST_INFO = {"keyring", PROJECT["name"]}
# The command line imports neither the API nor the window.
CLI_EXCLUDES = [
    *EXCLUDES,
    INFO.api_package,
    INFO.ui_package,
    "cornea",
    "webview",
    "fastapi",
    "uvicorn",
]


class Collected:
    """Data files, native libraries and hidden imports gathered for one executable."""

    def __init__(self) -> None:
        self.datas: list[Any] = []
        self.binaries: list[Any] = []
        self.hiddenimports: list[str] = []

    def package(self, name: str) -> None:
        """Collect a package's data files, native libraries and submodules.

        Its ``.dist-info`` folder is left out; ``KEEP_DIST_INFO`` lists the exceptions.
        """
        if importlib.util.find_spec(name) is None:
            return
        # Not collect_all(): it also copies every .py file as data, a second copy of code that is
        # already frozen into the executable.
        # Not __pycache__ either: the CLI and UI builds run side by side, and one can be writing a
        # .pyc (as a temporary file) in the library folder the other is collecting from.
        self.datas.extend(
            item
            for item in collect_data_files(name)
            if not str(item[1]).endswith(".dist-info") and "__pycache__" not in Path(item[0]).parts
        )
        self.binaries.extend(collect_dynamic_libs(name))
        self.hiddenimports.extend(collect_submodules(name))


def _dist_info_wanted(dest: str) -> bool:
    """Whether a collected file is outside every ``.dist-info`` folder, or inside a kept one."""
    folder = Path(dest).parts[0] if Path(dest).parts else ""
    if not folder.endswith(".dist-info"):
        return True
    name = folder.removesuffix(".dist-info").rsplit("-", 1)[0]
    return name.lower().replace("-", "_").replace(".", "_") in {
        keep.lower().replace("-", "_").replace(".", "_") for keep in KEEP_DIST_INFO
    }


def cli_dependencies() -> Collected:
    """What the command line needs. The window's build includes these too."""
    collected = Collected()
    collected.hiddenimports.extend(collect_submodules(INFO.core_package))
    collected.hiddenimports.extend(collect_submodules(INFO.cli_package))
    core_data.collect(collected, INFO.core_package)
    # rich lazily imports a Unicode-version-specific submodule that static analysis cannot see.
    collected.package("rich")
    collected.package("typer")
    return collected


def ui_dependencies() -> Collected:
    """What the window needs, on top of the command line's. Windows only.

    Cornea serves the frontend and the API with uvicorn, FastAPI and Starlette, which load protocol
    and middleware modules by name; pywebview reaches WebView2 through pythonnet and clr_loader.
    """
    if not WINDOWS or importlib.util.find_spec("cornea") is None:
        raise SystemExit("The UI build needs Windows and cornea-shell (uv sync --group installer).")
    if not (UI_DIR / "dist" / "index.html").is_file():
        raise SystemExit(f"Build the frontend first: npm ci && npm run build in {UI_DIR}")
    collected = Collected()
    for package in (
        "cornea", "webview", "clr_loader", "pythonnet", "proxy_tools", "bottle", "uvicorn",
        "fastapi", "starlette", "pydantic", "pydantic_settings", "pydantic_core", "anyio", "h11",
    ):  # fmt: skip
        collected.package(package)
    collected.hiddenimports.extend(collect_submodules(INFO.api_package))
    collected.hiddenimports.extend(collect_submodules(INFO.ui_package))
    # The window finds the bundle through its package (Static(package=<ui package>, ...)).
    collected.datas.append((str(UI_DIR / "dist"), f"{INFO.ui_package}/ui/dist"))
    config = UI_DIR.parent / "_config" / "app.desktop.toml"
    collected.datas.append((str(config), f"{INFO.ui_package}/_config"))
    return collected


def _entry_script(script: str) -> str:
    """Write the small script PyInstaller freezes for one console script of pyproject.toml."""
    module, function = SCRIPTS[script].split(":")
    path = Path(CONF["workpath"]) / f"entry_{script}.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "import multiprocessing\n"
        f"from {module} import {function}\n\n"
        'if __name__ == "__main__":\n'
        "    multiprocessing.freeze_support()\n"
        f"    raise SystemExit({function}())\n",
        encoding="utf-8",
    )
    return str(path)


def _description(script: str) -> str:
    project = INFO.ui_project if script == UI_SCRIPT else PROJECT
    return str(project.get("description", INFO.title))


def executable(
    script: str,
    collected: Collected,
    shared: Iterable[Collected] = (),
    excludes: Sequence[str] = (),
    *,
    console: bool = True,
) -> tuple[Analysis, EXE]:
    """Analyse one console script and describe its executable.

    ``shared`` are extra collections added to this executable only (the window's, for example);
    each executable carries its own pure-Python modules, and the build folder shares one ``lib/``.
    """
    parts = [collected, *shared]
    analysis = Analysis(
        [_entry_script(script)],
        pathex=[str(path) for path in INFO.source_dirs],
        binaries=[item for part in parts for item in part.binaries],
        datas=[item for part in parts for item in part.datas],
        hiddenimports=[item for part in parts for item in part.hiddenimports],
        hookspath=[],
        hooksconfig={},
        runtime_hooks=[],
        excludes=list(excludes),
        noarchive=False,
    )
    # PyInstaller's own hooks add a .dist-info folder for every package they collect.
    analysis.datas[:] = [item for item in analysis.datas if _dist_info_wanted(item[0])]
    exe = EXE(
        PYZ(analysis.pure),
        analysis.scripts,
        [],
        exclude_binaries=True,
        name=script,
        console=console,
        icon=str(ICON_SOURCE) if WINDOWS and ICON_SOURCE else None,
        version=version_info.build(INFO, _description(script)) if WINDOWS else None,
        upx=False,
        # Everything but the executables goes in lib/ (COLLECT follows the EXE).
        contents_directory="lib",
    )
    return analysis, exe
