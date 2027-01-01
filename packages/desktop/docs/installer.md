# Desktop installer

`packages/desktop` builds the Windows app and its setup. The release workflow builds both and
attaches them to the GitHub release.

## Requirements

- Windows 11
- [uv](https://docs.astral.sh/uv/) and Python 3.13
- Node.js, for the front end
- A C compiler for Nuitka (it offers to download one)
- NSIS, for `--setup` (version in `installer/tools.toml`)

## Build

From the repository root:

```bash
python packages/desktop/scripts/build.py          # portable zip
python packages/desktop/scripts/build.py --setup  # zip and setup.exe
```

| Option | Does |
| --- | --- |
| `--setup` | Also build the NSIS setup |
| `--no-build` | Reuse the wheels already in `--wheels` |
| `--wheels DIR` | Folder for the wheels and results (default `dist/`) |
| `--python X.Y` | Python version of the app (default 3.13) |

The results are `dist/penzo-desktop-<version>-windows-x64.zip` and `...-setup.exe`.

## How it works

1. Build the front end, then compiled (Nuitka) wheels of `penzo`, `penzo-api` and `penzo-desktop`.
2. Install them into `.freeze/venv` with the dependencies and PyInstaller pinned in `uv.lock`
   (PyInstaller is in the desktop package's `installer` group).
3. Freeze with `installer/pyinstaller/penzo.spec`: `penzo.exe` and `lib/`. The `.py` files of the
   packages in `compile` in `installer/build.toml`, including core's database migrations, ship as
   `.pyc`.
4. Sign `penzo.exe`, if a certificate is given, and copy `EULA.txt` into the folder.
5. Zip the folder and, with `--setup`, wrap it with `installer/windows/setup.nsi`. This
   downloads Microsoft's WebView2 bootstrapper, checks its signature and packs it into the setup,
   so `--setup` needs an internet connection.

Names, the product GUID and the frozen libraries are in `installer/build.toml`. Never change the
GUID after the first release.

## Setup behaviour

- Shows the end user licence agreement in `installer/EULA.txt` and keeps a copy in the app folder,
  beside the Apache `LICENSE.txt`.
- Installs for the current user by default; "all users" needs administrator rights.
- If the WebView2 runtime is missing, installs it (this needs an internet connection). If that
  fails, setup says where to get it and still finishes.
- Adds a Start menu folder and, if chosen, a desktop shortcut.
- Uninstall removes only what setup installed. Your data in
  `%LOCALAPPDATA%\ColdSoft Technologies\Penzo` stays unless you agree to remove it.
- Silent use: `setup.exe /S [/allusers | /currentuser] [/DESKTOP] [/D=C:\folder]` and
  `uninstall.exe /S [/PURGE]` (`/PURGE` also removes your data).

`penzo.exe` has no console, so its output shows only when redirected, for example
`penzo.exe --version | more`.

## Signing

Signing is optional. Set `SIGN_PFX` and `SIGN_PASSWORD` to sign the app, the setup and the
uninstaller with `signtool`. Without them the
files are unsigned. `SIGN_TIMESTAMP_URL` changes the timestamp server and `SIGN_TRUSTED=1` also
verifies the signature.
