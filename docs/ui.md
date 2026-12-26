# UI

The desktop window is hosted by [Cornea Shell](https://github.com/coldsofttech/CorneaShell) (`cornea-shell`). It runs on Windows only; the library, command line and API work on every system.

## Static files, dynamic app

Cornea serves the built files in `ui/dist`, and the page is a single-page app that talks to Python while it runs:

- **Data:** `fetch('/api/v1/...')` calls the `penzo_api` routes and gets JSON.
- **Native actions:** `POST /api/bridge/<action>` runs a Python function listed in `_actions.py`: `app_info`, `get_theme`, `set_theme` and `log_ui_error`.

Cornea hosts the page and the API on one address, behind a start-up token that becomes a session cookie, a host and origin check, and strict response headers. See [security](security.md).

## Layout

All paths are under `packages/desktop/src/penzo_desktop/`.

```text
__main__.py             the `penzo-desktop` command: options, output, exit code
_app.py                 builds the Cornea shell: serves dist, mounts the API, registers actions
_actions.py             the native actions
_preferences.py         the saved theme (desktop.json in the data folder)
_settings.py            paths and identity, read from the config file
_errors.py              errors the app raises
_config/                app.desktop.toml and its loader
ui/src/api/             calls to Python: core (HTTP and bridge), families, profiles
ui/src/features/        one folder per area: auth, home, profiles, settings
ui/src/shared/          components used by more than one feature, one folder each
ui/src/hooks/           useAction, useTheme
ui/src/logs/            reports a crashed screen to Python
ui/src/styles/          colour tokens, base, layout and form styles
```

`_app.py` only wires things together. It must not hold business logic, and `penzo_api` and `penzo` must never import `penzo_desktop`.

## Configuration

`_config/app.desktop.toml` holds the title, app id, dev server, icon, window size and loading screen. It ships in the wheel and in the frozen build.

## Running it

```bash
uv sync
npm ci --prefix packages/desktop/src/penzo_desktop/ui
npm run build --prefix packages/desktop/src/penzo_desktop/ui
uv run python -m penzo_desktop                 # window
uv run python -m penzo_desktop --no-window     # prints an address for a browser
uv run python -m penzo_desktop --dev           # Vite with hot reload (needs Node)
```

`--dev` starts `npm run dev` through Cornea and relaxes the content security policy for Vite. Use it only while developing.

`--mode lan`, `tailscale` and `cloudflared` serve the same interface to other devices without a
window. See [security](security.md#network-modes).

## Writing the frontend

- Plain JavaScript with JSX. Call Python only through `src/api/`.
- Colours come from `styles/tokens.css`, which defines the light and dark themes. Use the variables, not literal colours.
- Icons are [Bootstrap Icons](https://icons.getbootstrap.com/) through the `Icon` component. They are bundled, so nothing loads from the internet.
- Cornea's policy forbids inline scripts and styles, so put styles in CSS files.
- The webview drops browser storage when it closes; keep anything lasting in Python.
- Crash reports carry the kind of error and the component, never the error message.
- `npm run lint`, `npm test` (Vitest, Testing Library and an accessibility check) and `npm run build` run in CI.

## Packaging

Users get the window from the Windows installer, which freezes `ui/dist` and the config file into the build (`installer/pyinstaller/ui.spec`) and needs no Node. The window and taskbar icon is `ui/public/icon.png`. The setup and standalone executables are described in [packaging](packaging.md).

## Tests

The Python tests in `packages/desktop/tests/unit/` replace Cornea's `Shell`, so no window opens. In `tests/integration/`, a Windows-only test starts the real server without a window and needs a built `dist`, and another starts the built `penzo-desktop.exe`.
