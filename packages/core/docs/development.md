# Development

How to work on the `penzo` package (`packages/core`). For how it is built, see
[architecture](architecture.md); for running tests, see [testing](testing.md).

## Layout

```text
src/penzo/      the library (typed)
tests/unit/     unit tests, one folder per area
tests/integration/  slower tests, including performance targets
scripts/        enum stubs, wheel smoke test and the feed tools
docs/           package documentation
pyproject.toml  package metadata and tool configuration
setup.py        compiles the package with Nuitka when PYD_BUILD=1
CHANGELOG.md    what changed in each release
```

The package is a member of the workspace in the repository root, so the root `uv.lock` locks its
dependencies.

## Tooling

| Purpose | Tool |
| --- | --- |
| Environment, dependencies, build | [uv](https://docs.astral.sh/uv/) with setuptools |
| Lint and format | Ruff (line length 100) |
| Type checking | mypy (strict) |
| Tests and coverage | pytest with pytest-cov (80% minimum), Hypothesis |
| Database | SQLAlchemy with Alembic migrations |
| Compiled wheels | Nuitka, through cibuildwheel |

## Set up and run

```bash
uv sync --locked    # from the repository root: create .venv and install everything
cd packages/core
uv run python -c "from penzo import __version__; print(__version__)"
```

## Checks

Run from `packages/core`:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest tests/unit/<area> --no-cov   # only what your change touches
```

## Changing the database

1. Change the table class, for example `_db/_migrations/_tables/_family_tables.py`.
2. Add a numbered migration in `_db/_migrations/versions/`. Don't edit a released one.
3. For a new table, put it in `_db/_migrations/_tables/` and import it in `_db/_migrations/env.py`.
4. Test the change under `tests/unit/_db/`.

## Adding a public name

1. Add it to its area (for example `money/`, `families/` or `accounts/`) and that folder's `__all__`.
2. Export it from `penzo/__init__.py` only if it belongs at the top level.
3. Add tests, and update the [README](../README.md) and the `[Unreleased]` section of the
   [changelog](../CHANGELOG.md).

## Rules to keep

- The library never prints or exits the process. Report through return values, exceptions and
  `logging`.
- Everything but the public names starts with `_`.
- Import heavy modules inside the function that uses them, or under `TYPE_CHECKING` for
  annotations, so `import penzo` stays cheap. Never use a lazy import to hide a circular import.
- Keep source and test files to 200 lines or fewer (300 is the hard limit).

## Building

See [packaging](packaging.md).
