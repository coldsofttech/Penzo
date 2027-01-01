# Development

## Third-party licences

After adding or removing a runtime dependency, or changing what the installer excludes, run `uv run python tools/third_party_licences/third_party_licences.py` and commit
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). A desktop test fails while the list is out of date.

## Layout

The repository is a [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/): one lock file and virtual environment for every package.

```text
packages/addon-api/    the contract with licensed add-ons (src, tests)
packages/api/          the HTTP API (src, tests, scripts, docs)
packages/core/         the penzo package (src, tests, scripts, docs)
packages/desktop/      the Windows app (src, tests, scripts, installer, docs)
pages/                 GitHub Pages (see website.md)
tools/                 developer scripts, such as PDF redaction (see tools/pdf_redactor/README.md)
pyproject.toml         workspace members, dev dependencies and tool configuration
uv.lock                locked dependencies (commit this file)
.python-version        Python version used for development
```

Each package's `pyproject.toml` holds its metadata and its own tool settings, so tools also work when run from that folder. To add a package, list it under `[tool.uv.workspace]`, extend the ruff, mypy and pytest paths in the root `pyproject.toml`, then add it to CI.

## Debugging the app in a browser

`penzo-desktop --browser` (or `--no-window`) serves the app on this computer and prints its address
instead of opening a window, so you can use the browser's developer tools. It combines with `--demo`.
The address signs a browser in, so treat it as a secret. It is a debugging aid, not a way for users
to reach Penzo: that is the Remote add-on.

## Tooling

| Purpose | Tool |
| --- | --- |
| Environment, dependencies, build | [uv](https://docs.astral.sh/uv/) with setuptools |
| Lint and format | Ruff |
| Type checking | mypy (strict) |
| Tests and coverage | pytest with pytest-cov (80% minimum) |
| Front end (desktop UI and GitHub Pages) | Node.js 22 or later with npm, Vite and Vitest |
| Front end lint and format (desktop UI) | ESLint and Prettier |

```bash
uv sync                                  # create .venv and install dev dependencies
uv run pre-commit install --hook-type pre-commit --hook-type post-commit
uv run ruff check packages/<package>     # lint
uv run ruff format packages/<package>    # format
uv build --package penzo                 # build sdist and wheel
```

The pre-commit hooks also regenerate the enum stubs, the OpenAPI contract and the plans comparison
when their sources change. The front end hooks need `npm ci` first, in
`packages/desktop/src/penzo_desktop/ui`.

Run `mypy` and `pytest` from the package's folder, so its own settings apply. Integration tests live under `tests/integration/`; they are left out of the default run and run in CI. Performance tests are integration tests that fail when a timing target is missed, for example `uv run pytest -m integration --no-cov` in `packages/core`.

## CI

[ci.yml](../.github/workflows/ci.yml) works out what changed and calls two reusable workflows. [ci-packages.yml](../.github/workflows/ci-packages.yml) runs lint, tests, integration tests, a build and a compiled build once per package; [ci-desktop.yml](../.github/workflows/ci-desktop.yml) runs the desktop jobs. The `repo lint` job checks everything outside `packages/`, and `ci` is the single required check.

## Releasing

Publishing a GitHub release tagged `v<version>` runs [release.yml](../.github/workflows/release.yml). Bump `__version__` in each package and move the changelog entries first. The packages share one tag, so their versions must match, except `penzo-addon-api`, which is versioned on its own.

Only `penzo` goes to PyPI, as compiled wheels. The `penzo-addon-api` wheel and the Windows setup and
zip are attached to the GitHub release. The installers are signed when the signing secrets are set.

For each package, see [core](../packages/core/docs/development.md), [api](../packages/api/docs/development.md) and [desktop](../packages/desktop/docs/development.md).
