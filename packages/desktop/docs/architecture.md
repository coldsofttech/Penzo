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
  __init__.py        the version
  __main__.py        the command: arguments, output and exit code
  _app.py            builds the shell and connects it to the API
  _window.py         window behaviour
  _actions.py        native actions the front end can call
  _activate.py       installs a licence file
  _addons_folder.py  the addons folder beside the installed app
  _dev_server.py     where --dev runs Vite
  _errors.py         the error raised when the UI cannot start
  _settings.py       the values read from _config/
  _config/           the settings files and their loader
  _demo/             the temporary data of --demo
    _folder.py         the throwaway data folder, family and profiles
    _file.py           reads and checks the sample data file
    _catalog.py        adds its categories and merchants
    _accounts.py       adds its accounts and transactions
  _preferences/      choices kept between runs
    _window.py         theme, menu and accounts view
    _tables.py         table columns and page size
    _widgets.py        home page widgets
    _money_colours.py  colours of money in, money out and transfers
  _remote/           access from other devices: --mode lan, tailscale and cloudflared
    _serve.py          starts the chosen mode
    _gateway.py        checks each request from another device
    _pairing.py        pairing codes and cookies for --qr
    pairing.html.tmpl  the pairing page
    _throttle.py       slows down guessing
    _certs.py          the certificate of --mode lan
    _forwarder.py      HTTPS for --mode lan
    _tunnels.py        tailscale and cloudflared
  ui/                the front end (React, built with Vite)
```

## Settings

Fixed values live in TOML files in `_config/`, not in the code. `_settings.py` reads them.

| File | Holds |
| --- | --- |
| `app.desktop.toml` | app identity, front end paths, window size and loading screen |
| `demo.penzo.toml` | `--demo`: months of sample data, data file name, temporary folder |
| `preferences.penzo.toml` | window choices, table columns, page sizes and money colours |
| `widgets.penzo.toml` | what each home page widget may save |
| `remote.penzo.toml` | certificate, HTTPS listener, request checks, pairing, throttling and tunnels |

These files ship with the app; they are not settings for users to edit. Keep in mind:

- The front end has to know a new column, widget or colour too.
- Renaming a preference file or key loses what profiles already saved.
- `data_dir_variable` must match the variable `penzo-api` reads, or `--demo` uses your own data.
- `remote.penzo.toml` holds security limits. See [Security](security.md).

## Packaging

With `PYD_BUILD=1`, `setup.py` compiles the package with Nuitka and copies the settings, the
pairing page and the built front end (`ui/dist`) beside the binary. A new kind of data file must
be added to `package-data` in `pyproject.toml` and `_DATA_PATTERNS` in `setup.py`. The Windows app and its setup are built from that
wheel; see [Desktop installer](installer.md).
