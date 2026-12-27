# Architecture

How the repository fits together. For day-to-day commands, see [development](development.md).

## Packages

Penzo is a [uv workspace](https://docs.astral.sh/uv/concepts/projects/workspaces/) with one lock file for every package.

| Package | What it does |
| --- | --- |
| `packages/addon-api` | The contract between Penzo and licensed add-ons. |
| `packages/api` | The HTTP API: a thin FastAPI layer that checks input, signs callers in and calls `penzo`. It holds no business logic. See its [architecture](../packages/api/docs/architecture.md). |
| `packages/cli` | The `penzo-cli` command line. See [architecture](../packages/cli/docs/architecture.md). |
| `packages/core` | The application core: families, profiles, accounts and money, stored in local encrypted databases. See its [architecture](../packages/core/docs/architecture.md). |
| `packages/desktop` | The Windows app: a native window serving the React front end and the API from one local server. It holds no business logic. See its [architecture](../packages/desktop/docs/architecture.md). |

## How the packages fit together

Dependencies run one way: `desktop` uses `api`, and `api` and `cli` use `core` (the `penzo` distribution). `core` never imports any of them.

```mermaid
flowchart LR
    W[desktop window] -->|HTTP| P[penzo-api]
    A[other application] -->|HTTP| P
    T[penzo-cli] -->|calls| C[penzo core]
    P -->|calls| C
    A2[Python code] --> C
    C <--> D[(family databases)]
```

## Desktop installer

The installer belongs to the desktop package. `packages/desktop/scripts/build.py` drives it:

```mermaid
flowchart LR
    UI[front end build] --> W[compiled wheels of core, api, desktop]
    W -->|PyInstaller| F[penzo.exe and lib]
    F --> Z[portable zip]
    F -->|NSIS| S[setup.exe]
```

`packages/desktop/installer/` holds `build.toml` (names, product GUID, frozen libraries),
`tools.toml` (the NSIS version), `pyinstaller/` (the freeze spec) and `windows/` (the NSIS script).
See [Desktop installer](../packages/desktop/docs/installer.md).

## Workflows

| Workflow | Runs on | Purpose |
| --- | --- | --- |
| `ci.yml` | Pull request, push to `main` | Lint, tests and builds. The final `ci` job gates on all of them. |
| `build.yml` | Pull request that touches the app | Builds the desktop setup, then installs, runs and uninstalls it. |
| `api-compat.yml` | Pull request that changes the OpenAPI contract | Reports breaking API changes with oasdiff. Not required. |
| `security.yml` | Pull request, push to `main`, weekly, manual | Semgrep scan. |
| `dependency-review.yml` | Pull request | Blocks newly added vulnerable dependencies. |
| `audit.yml` | Weekly, manual, lock file changes | Audits the locked Python and front end dependencies. |
| `release.yml` | GitHub release published | Checks the tag, publishes to PyPI and attaches the files to the release. |

Shared steps are composite actions under `.github/actions/`.
