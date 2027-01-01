# Development

How to work on the `penzo-desktop` package (`packages/desktop`). For how it is built, see
[architecture](architecture.md).

## Layout

```text
src/penzo_desktop/      the Python host
src/penzo_desktop/ui/   the front end, with its tests beside the sources
tests/                  unit/ and integration/ tests of the host; unit/ mirrors the source folders
scripts/                build.py and its helpers, and generate_plans.py
installer/              PyInstaller and NSIS files
setup.py                compiles the package with Nuitka when PYD_BUILD=1
CHANGELOG.md            what changed in each release
```

## Requirements

- Windows 11, to open the window
- [uv](https://docs.astral.sh/uv/) and Python 3.11 or newer
- Node.js (the version in `ui/.nvmrc`)

## Set up and run

```bash
uv sync --locked                                  # from the repository root
npm ci --prefix packages/desktop/src/penzo_desktop/ui
npm run build --prefix packages/desktop/src/penzo_desktop/ui
uv run penzo-desktop                              # open the window
```

For hot reload while working on the front end, no build is needed: `uv run penzo-desktop --dev`.

## Checks

Run only what your change touches. See [Testing](testing.md).

## Rules to keep

- Business logic stays in `penzo` and `penzo-api`; the host only opens the window and serves.
- Import modules inside the function or under `TYPE_CHECKING`.
- Aim for source files of 200 lines or fewer; 300 is the limit.
- Put fixed values in the TOML files of `_config/`; see
  [Settings](architecture.md#settings).
- Record changes in the `[Unreleased]` section of `CHANGELOG.md`.

## Building and releasing

See [Desktop installer](installer.md) to build the app and [Packaging and releasing](packaging.md)
for the release steps. See also [Security](security.md).

## Keyboard shortcuts

The list is `ui/src/config/shortcuts.json`; the key handler and the Help tab both read it.
To give a control a shortcut, spread `shortcutProps(id)` on it. Pro add-ons set
`data-shortcut="<id>"` on their own controls.

## Plans comparison

`pages/plans.json` is the one source of the Free and Pro comparison, for the desktop app and the
GitHub Pages site. Edit its `note` and `sections`; the `plans` pre-commit hook fills `values` from core and
copies the file to `ui/src/config/plans.json`. To run it by hand:
`uv run python packages/desktop/scripts/generate_plans.py`. Don't edit `values` or the copy.

A `{path}` in a cell is filled from `values` (the desktop uses the running app's values instead).
When a value is `null`, show the cell's `unknown` text, or "More".
