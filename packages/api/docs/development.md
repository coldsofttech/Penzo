# Development

How to work on the `penzo-api` package (`packages/api`). For how it is built, see
[architecture](architecture.md).

## Layout

```text
src/penzo_api/      the API (typed)
tests/              unit/ (mirrors src/penzo_api/) and integration/, with a shared conftest.py
scripts/            export_openapi.py, which writes docs/openapi.json
docs/               package documentation and the generated openapi.json
pyproject.toml      package metadata and tool configuration
setup.py            compiles the package with Nuitka when PYD_BUILD=1
CHANGELOG.md        what changed in each release
```

The package is a member of the workspace in the repository root, so the root `uv.lock` locks its
dependencies.

## Tooling

| Purpose | Tool |
| --- | --- |
| Environment, dependencies, build | [uv](https://docs.astral.sh/uv/) with setuptools |
| Web framework | FastAPI, served by uvicorn |
| Lint and format | Ruff (line length 100) |
| Type checking | mypy (strict) |
| Tests and coverage | pytest with pytest-cov (80% minimum), pytest-xdist and Schemathesis |

## Set up and run

```bash
uv sync --locked                 # from the repository root
export PENZO_API_AUTH_MODE=none  # local development only
uv run python -m penzo_api       # serve on 127.0.0.1:8000
```

Instead of turning authentication off, you can set `PENZO_API_API_KEYS` (see the
[README](../README.md)). Both can also go in a `.env` file.

## Checks

Run from `packages/api`, and only what your change touches:

```bash
uv run pytest tests/unit --no-cov            # unit tests
uv run pytest -m integration tests --no-cov  # end-to-end and contract tests
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

The pytest settings require 80% coverage of `penzo_api`, so a run of a few tests fails on coverage
unless you pass `--no-cov`. Integration tests are left out of the default run.

## Tests

- **Unit tests** call the app through FastAPI's test client. They sit in the folder that matches
  the code they test, such as `unit/routers/v1/_accounts/`.
- **Integration tests** run against a real server and include the Schemathesis contract test. They
  need no network.

## Test reports

Every pytest run writes a self-contained HTML report to `test-report/api.html`, under the folder you
run it from, and prints the 25 slowest tests.

## Changing the API

1. Add the route in `routers/v1/_<area>/` and its models in `schemas/v1/_<area>/`. Handlers stay
   thin and return a schema. Include a new router in `routers/v1/__init__.py`, keeping fixed paths
   ahead of paths with an ID that would also match them.
2. Regenerate the contract and commit it:
   `uv run python packages/api/scripts/export_openapi.py` (from the repository root).
3. Add a test, and update the README and the `[Unreleased]` section of `CHANGELOG.md`.

The pre-commit hook `openapi` regenerates the contract when the source of `penzo_api` or `penzo`
changes, and stops the commit if the file changed, so stage it and commit again. CI runs the same
hook and fails on an outdated contract. A pull request that changes the contract is also checked
for breaking changes; those go in a new `/api/v2` router. A finding accepted after review is
listed in [`oasdiff-ignore.txt`](../oasdiff-ignore.txt).

## Rules to keep

- Logic stays in `penzo`, which never imports the API.
- Other packages import only from `penzo_api`. Export a new name there when a host needs it.
- New modules and folders are private (`_` prefix), and every folder has an `__init__.py`.
- Settings are read through `get_settings()`, never `os.environ`, and are documented in the README.
- Never log keys or request bodies, and never return the text of an unexpected error.
- Use `def` for handlers that may block and `async def` only when everything inside is awaited.
- Import heavy modules inside the function or under `TYPE_CHECKING`.
- Aim for source files of about 200 lines; 300 is the limit.

## Building

```bash
uv build --package penzo-api     # from the repository root: plain-Python wheel and sdist
PYD_BUILD=1 uv build --package penzo-api --wheel   # compiled wheel (needs a C compiler)
```

The release steps are in the [releasing guide](../../../docs/development.md#releasing).
