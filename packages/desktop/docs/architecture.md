# Architecture

How the `penzo-desktop` package is put together. For running it, see the [README](../README.md).

## Overview

The package has two parts: a small Python host that opens the window, and a React front end. The
host uses [Cornea Shell](https://pypi.org/project/cornea-shell/) to serve the built front end and
the [penzo-api](../../api/docs/architecture.md) routes from one local server. It holds no business
logic.

```mermaid
flowchart LR
    subgraph window[Desktop window]
        UI[React UI]
    end
    UI -->|/api/v1| S[Cornea Shell]
    S -->|serves| B[built front end]
    S -->|mounts| A[penzo_api]
    A -->|calls| E[penzo]
    E --> D[(family data)]
```

The window is Windows only. On other systems the command prints an error and exits with code 1.

## Python host

```text
src/penzo_desktop/
  __init__.py    the version
  __main__.py    the command: arguments, output and exit code
  _app.py        builds the shell and connects it to the API
  _window.py     window behaviour
  _actions.py    native actions the front end can call
  _demo/         the temporary data of --demo
    _folder.py     the throwaway data folder, family and profiles
    _file.py       reads and checks the sample data file
    _catalog.py    adds its categories and merchants
    _accounts.py   adds its accounts and transactions
  _errors.py     the error raised when the UI cannot start
  _preferences/  choices kept between runs
    _window.py     theme, menu and accounts view
    _tables.py     table columns and page size
  _settings.py
  _remote/       access from other devices: --mode lan, tailscale and cloudflared
  _config/       app.desktop.toml and its loader
  ui/            the front end (React, built with Vite)
```

## Packaging

With `PYD_BUILD=1`, `setup.py` compiles the package with Nuitka and copies the settings and the
built front end (`ui/dist`) beside the binary. The Windows app and its setup are built from that
wheel; see [Desktop installer](installer.md).
