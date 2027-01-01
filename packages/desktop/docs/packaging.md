# Desktop packaging and releasing

The app is released as Windows downloads on GitHub; nothing of it is published to PyPI.

## What is built

| File | Built with |
| --- | --- |
| `penzo-desktop-<version>-windows-x64.zip` (portable) | `python packages/desktop/scripts/build.py` |
| `penzo-desktop-<version>-windows-x64-setup.exe` | `python packages/desktop/scripts/build.py --setup` |

For requirements, options and setup behaviour, see [Desktop installer](installer.md). The version
is read from `__version__` in `src/penzo_desktop/__init__.py`.

## Checks on pull requests

On a pull request that touches the app, [build.yml](../../../.github/workflows/build.yml) builds the
app and the setup with the same script as a release, unsigned, then installs, runs and uninstalls
the setup.

## Releasing

Publishing a GitHub release tagged `v<version>` runs
[release.yml](../../../.github/workflows/release.yml), which checks the tag against `__version__`, builds the app and the setup, signs
them if a certificate is configured and attaches them to the release with their checksums.

To sign releases, add the secrets `WINDOWS_SIGNING_PFX_BASE64` (the certificate, base64) and
`SIGNING_PASSWORD`. Without both, the files are built unsigned.
