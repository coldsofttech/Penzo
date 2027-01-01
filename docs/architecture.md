# Architecture

How the repository fits together. For day-to-day commands, see [development](development.md).

## Packages

Penzo is a [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/) with one lock file for every package.

| Package | What it does |
| --- | --- |
| `packages/addon-api` | The contract between Penzo and licensed add-ons. |
| `packages/api` | The HTTP API: a thin FastAPI layer that checks input, signs callers in and calls `penzo`. It holds no business logic. See its [architecture](../packages/api/docs/architecture.md). |
| `packages/core` | The application core: families, profiles, accounts and money, stored in local encrypted databases. See its [architecture](../packages/core/docs/architecture.md). |
| `packages/desktop` | The Windows app: a native window serving the React front end and the API from one local server. It holds no business logic. See its [architecture](../packages/desktop/docs/architecture.md). |

Two other folders are not packages: `pages/` is the [GitHub Pages](website.md) site and `tools/` holds developer scripts.

## How the packages fit together

Dependencies run one way: `desktop` uses `api`, and `api` uses `core` (the `penzo` distribution). `core` never imports any of them.

Licensed add-ons are separate distributions. `core` finds the installed ones through Python entry
points, without importing them by name, and none of the packages above depends on `addon-api`: it is
what an add-on builds against. See [add-ons](../packages/core/docs/architecture.md).

```mermaid
flowchart LR
    W[desktop window] -->|HTTP| P[penzo-api]
    A[other application] -->|HTTP| P
    P -->|calls| C[penzo core]
    A2[Python code] --> C
    C <--> D[(family databases)]
```

## Desktop installer

The installer belongs to the desktop package. `packages/desktop/scripts/build.py` drives it:

```mermaid
flowchart LR
    UI[front end build] --> W[compiled wheels of core, api, desktop]
    W -->|PyInstaller| F[penzo.exe and lib]
    F -->|sign| G[app folder]
    G --> Z[portable zip]
    G -->|NSIS| S[setup.exe]
    V[WebView2 bootstrapper] --> S
```

`packages/desktop/installer/` holds `build.toml` (names, product GUID, frozen libraries),
`tools.toml` (the NSIS version), `pyinstaller/` (the freeze spec) and `windows/` (the NSIS scripts).

Signing happens only when a certificate is configured. The WebView2 bootstrapper is downloaded from
Microsoft at build time and its signature is checked; setup uses it to install WebView2.
See [Desktop installer](../packages/desktop/docs/installer.md).

## Workflows

| Workflow | Runs on | Purpose |
| --- | --- | --- |
| `ci.yml` | Pull request, push to `main`, manual | Lint, tests and builds. The final `ci` job gates on all of them. |
| `ci-packages.yml` | Called by `ci.yml` | Lint, tests and builds for each package. |
| `ci-desktop.yml` | Called by `ci.yml` | Lint, UI and tests for the desktop app. |
| `build.yml` | Pull request that touches the app, manual | Builds the desktop setup, then installs, runs and uninstalls it. |
| `api-compat.yml` | Pull request that changes the OpenAPI contract or `core` | Reports breaking changes to the HTTP API and the Python library. Not required. |
| `security.yml` | Pull request, push to `main`, weekly, manual | Semgrep scan. |
| `dependency-review.yml` | Pull request | Blocks newly added vulnerable dependencies. |
| `audit.yml` | Weekly, manual, lock file changes | Audits the locked Python and front end dependencies. |
| `release.yml` | GitHub release published | Checks the tag, publishes `penzo` to PyPI, and attaches the wheels and Windows installers to the release. |
| `feed.yml` | Release published, push to `main` that touches GitHub Pages or the feed, manual | Publishes GitHub Pages and the update feed. |
| `labels.yml` | Push to `main` that changes `.github/labels.json`, manual | Syncs the issue labels. |

Shared steps are composite actions under `.github/actions/`.
