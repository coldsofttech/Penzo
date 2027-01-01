# Testing

How the `penzo` tests are organised and how to run them.

## Where tests live

Unit tests are in `packages/core/tests/unit`, one folder per area:

```text
tests/unit/_db/             the database file, migrations and default path
tests/unit/accounts/        accounts
tests/unit/addons/          add-on discovery and family limits
tests/unit/categories/      categories and subcategories
tests/unit/countries/       countries
tests/unit/data/            ids, dates, timestamps and soft deletes
tests/unit/diagnostics/     installation checks
tests/unit/exports/         CSV and full exports
tests/unit/families/        creating, verifying and limiting families
tests/unit/feed/            the signed feed
tests/unit/icons/           the icon catalogue
tests/unit/importers/       statement import
tests/unit/institutions/    institutions
tests/unit/licensing/       device ids and licence errors
tests/unit/logs/            log files, settings and redaction
tests/unit/merchants/       merchants
tests/unit/money/           currencies, amounts and the sign convention
tests/unit/notifications/   notifications
tests/unit/profiles/        profiles
tests/unit/transactions/    transactions
```

`tests/integration/` holds the slower tests, including performance tests that fail when a timing
target is missed, and `tests/fixtures/` the sample files.

## Running

Run only what your change touches, from `packages/core`:

```bash
uv run pytest tests/unit/money --no-cov  # one area
uv run pytest -m integration --no-cov    # integration tests
uv run pytest -n auto                    # everything else, in parallel
```

The package requires 80% coverage of `penzo`, so a run of a few tests fails on coverage unless you
pass `--no-cov`.

Tests marked `@pytest.mark.integration` are skipped by a normal run.

## Test reports

Every run writes a self-contained HTML report to `test-report/core.html` and prints the 25 slowest
tests. A later run overwrites the report.

## Writing tests

- Pass `tmp_path` to `penzo.client()` as the data folder. Never use the real data folder.
- Tests can run in any order and in parallel, so they must not share state.
- Mark a test `integration` if it needs the network or a built wheel.
- Test through the public names where possible.
- Replace installed add-ons with a stand-in (see `tests/unit/families/test_family_limit.py`), so results
  don't depend on what is installed.
- Keep every test file to 200 lines or fewer; split by topic instead of growing a file.
- Add a test for every bug fix and new behaviour.

## CI

[ci.yml](../../../.github/workflows/ci.yml) calls
[ci-packages.yml](../../../.github/workflows/ci-packages.yml), which runs the unit tests on Python
3.11 to 3.15 on Linux, and on 3.11 on Windows, and the integration tests the same way. One
job measures coverage. macOS is optional:
[ci-macos.yml](../../../.github/workflows/ci-macos.yml) runs on 3.11 when started by hand. The pre-commit hooks run `mypy` and the unit tests too.
