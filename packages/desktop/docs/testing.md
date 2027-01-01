# Desktop testing

## Where tests live

```text
packages/desktop/tests/unit/          fast tests of the host, run by default
packages/desktop/tests/integration/   the real command, window and built app
src/penzo_desktop/ui/src/             front end tests, beside the sources
```

`unit/` uses the same folders as the source (`_demo/`, `_preferences/`); tests of
top-level modules sit directly in it.

## Python

From `packages/desktop`:

```bash
uv run pytest tests/unit --no-cov            # unit tests
uv run pytest tests/unit/_demo --no-cov      # one folder
uv run pytest -m integration tests --no-cov  # integration tests
uv run pytest                                # all unit tests, with coverage (80% minimum)
```

The window tests need Windows and the built front end. The built-app test needs
`scripts/build.py` to have run, and is skipped otherwise. Every run writes an HTML report to
`test-report/desktop.html`.

## Front end

From `packages/desktop/src/penzo_desktop/ui`:

```bash
npm ci
npm test
npm run lint
npm run format:check
```

## CI

[ci-desktop.yml](../../../.github/workflows/ci-desktop.yml) lints, tests and builds the front end on
Node.js 22 and 24, runs the unit tests on Python 3.11 to 3.15 on Linux and on 3.11 on Windows, and
runs the integration tests on Windows.
