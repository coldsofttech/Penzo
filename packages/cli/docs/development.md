# Development

How to work on the `penzo-cli` package (`packages/cli`). For how it is built, see
[architecture](architecture.md).

## Layout

```text
src/penzo_cli/   the command line (typed)
tests/           unit/ and integration/ tests, with a shared conftest.py
scripts/         update_cli_guide.py, which writes the command list in docs/guides/cli.md
docs/            architecture, development and guides/
setup.py         compiles the package with Nuitka when PYD_BUILD=1
CHANGELOG.md     what changed in each release
```

## Set up and run

```bash
uv sync --locked             # from the repository root
uv run penzo-cli --help
```

## Checks

Run from `packages/cli`, and only what your change touches:

```bash
uv run pytest tests/unit --no-cov            # unit tests
uv run pytest -m integration tests --no-cov  # integration tests
uv run ruff check .
uv run ruff format --check .
uv run mypy
```

## Adding a command

1. Add the logic to the `penzo` library as a plain function that returns a value or raises an
   exception. It must not print or exit.
2. Add a command to `src/penzo_cli/cli.py` that calls it, writes through the consoles in
   `output.py`, and raises `typer.Exit(code=1)` on failure.
3. Add a `--json` option if the command returns data.
4. Add tests with `typer.testing.CliRunner`, and update the README and the `[Unreleased]` section of
   `CHANGELOG.md`.

The pre-commit hook `cli guide` rewrites the command list in
[guides/cli.md](guides/cli.md) from the app, and CI fails if it is out of date. Do not edit the
text between the `commands` markers by hand.
