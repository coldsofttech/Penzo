# Desktop testing

## Where tests live

```text
packages/desktop/tests/unit/          fast tests of the host, run by default
packages/desktop/tests/integration/   the real command, window and built app
src/penzo_desktop/ui/src/             front end tests, beside the sources
```

`unit/` uses the same folders as the source (`_demo/`, `_preferences/`, `_remote/`); tests of
top-level modules sit directly in it.

## Python

From `packages/desktop`:

```bash
uv run pytest tests/unit --no-cov            # unit tests
uv run pytest tests/unit/_remote --no-cov    # one folder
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
npm run coverage
npm run lint
npm run format:check
```
