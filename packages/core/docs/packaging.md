# Packaging and releasing

How the `penzo` library (`packages/core`) is packaged. For working on it, see
[development](development.md).

## The package

The distribution is named `penzo` and holds the importable package `penzo`. It has no command and no
extras, depends on `sqlalchemy`, `alembic`,
`sqlcipher3-wheels`, `argon2-cffi`, `cryptography` and `pdfplumber`, and supports Python 3.11 and newer. The name and
dependencies come from `pyproject.toml`, the version from `__version__` in `src/penzo/__init__.py`,
and the description from the [README](../README.md).

## Builds

The build backend is setuptools. There are two kinds of build.

| Build | Command | Result |
| --- | --- | --- |
| Plain | `uv build` | a pure-Python wheel and an sdist, for development and checks |
| Compiled | `PYD_BUILD=1 uv build --wheel` | a wheel for one operating system and Python version |

Both write to `dist/`. The compiled build needs a C compiler.

With `PYD_BUILD=1`, `setup.py` compiles `penzo` with Nuitka into one extension module (`.pyd` on
Windows, `.so` elsewhere). Beside it is a `penzo/` folder with `.pyi` stubs made by mypy's
`stubgen`, a `py.typed` marker and the database migrations. The folder has no `__init__.py`, so
Python loads the binary. The only `.py` sources left are the migrations, which Alembic reads from
disk.

The TOML data files are compiled into the binary. During the build,
[embed_data.py](../../../tools/embed_data/embed_data.py) writes them into a private module and
removes it afterwards, and `_config/_sources.py` reads from it when it is there.

A new TOML file is embedded by itself, but must be read through `_config/_sources.py` and listed in
`package-data` in `pyproject.toml` for the plain build. Any other new data file must also be added
to `_DATA_DIRS` in `setup.py`.

## Release wheels

`[tool.cibuildwheel]` in `pyproject.toml` builds compiled wheels for CPython 3.11 to 3.14. Python
3.15 has no compiled wheel yet. Each wheel gets a smoke test, `scripts/wheel_smoke.py`: the unit
tests already run on the source in every pull request. CI builds the compiled wheels on Linux.

## Releasing

Publishing a GitHub release tagged `v<version>` runs
[release.yml](../../../.github/workflows/release.yml). It checks the tag against `__version__`,
builds the compiled wheels for Linux (x86_64 and ARM64), Windows (x86_64) and macOS (Intel and Apple
silicon), publishes them to PyPI with trusted publishing, and attaches them to the release. macOS is
optional: its wheels are built and added to PyPI separately, so nothing waits for them. No sdist
is published, so no `.py` sources are.
