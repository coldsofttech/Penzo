# Testing

How the `penzo` tests are organised and how to run them.

## Where tests live

Tests are in `packages/core/tests/unit`, one folder per area:

```text
tests/unit/addons/   add-on discovery and family limits
tests/unit/data/     ids, dates, timestamps and soft deletes
tests/unit/db/       the database file, migrations and default path
tests/unit/family/   creating, verifying and limiting families
tests/unit/money/    currencies, amounts and the sign convention
```

## Running

Run only what your change touches, from `packages/core`:

```bash
uv run pytest tests/unit/money --no-cov  # one area
uv run pytest -m integration --no-cov    # integration tests
uv run pytest -n auto                    # everything else, in parallel
```

The package requires 80% coverage of `penzo`, so a run of a few tests fails on coverage unless you
pass `--no-cov`.

Tests marked `@pytest.mark.integration` are skipped by a normal run. There are none yet.

## Test reports

Every run writes a self-contained HTML report to `test-report/core.html` and prints the 25 slowest
tests. A later run overwrites the report.

## Writing tests

- Use `tmp_path` for database files, or `penzo.client(":memory:")`. Never use the real data folder.
- Tests can run in any order and in parallel, so they must not share state.
- Mark a test `integration` if it needs the network or a built wheel.
- Test through the public names where possible.
- Replace installed add-ons with a stand-in (see `tests/unit/family/test_family_limit.py`), so results
  don't depend on what is installed.
- Keep every test file to 200 lines or fewer; split by topic instead of growing a file.
- Add a test for every bug fix and new behaviour.

## CI

CI does not run these tests yet. [ci.yml](../../../.github/workflows/ci.yml), and the pytest and
mypy pre-commit hooks, cover only the repository root, so run them locally before raising a pull
request.
