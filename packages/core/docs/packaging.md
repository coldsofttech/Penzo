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
`stubgen`, a `py.typed` marker, the TOML data files and the database migrations. The folder has no
`__init__.py`, so Python loads the binary. The only `.py` sources left are the migrations, which
Alembic reads from disk.

A new data file that the package reads at run time must be added in two places: `package-data` in
`pyproject.toml` for the plain build, and `_DATA_PATTERNS` or `_DATA_DIRS` in `setup.py` for the
compiled one.

## Release wheels

`[tool.cibuildwheel]` in `pyproject.toml` builds compiled wheels for CPython 3.11 to 3.14, limited
to 64-bit x86 on Windows. Python 3.15 has no compiled wheel yet.

## Releasing

`penzo` is not released automatically yet. No workflow builds or publishes `packages/core`, and
[release.yml](../../../.github/workflows/release.yml) publishes the repository root only. The root
project is named `Penzo`, which PyPI treats as the same name as `penzo`, so settle which of the two
owns it before the first release.
