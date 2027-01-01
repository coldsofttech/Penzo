# Profile and release feed

`.github/workflows/feed.yml` publishes a signed feed on GitHub Pages at
`https://coldsofttech.github.io/Penzo/feed/v1/`. It is built from the bank profiles in
`packages/core/src/penzo/importers/_profiles/data`, so there is nothing extra to edit or commit.

| File | Holds |
| --- | --- |
| `manifest.json` | A sequence number, the latest release, and each profile's ID, name, schema, minimum Penzo version, size and SHA-256 |
| `manifest.sig` | The key ID and Ed25519 signature of the manifest |
| `profiles/<country>/<name>.toml` | The profile files |

It runs when profiles change on `main`, when a release is published, and by hand.

## What the app checks

- The manifest is signed by a key embedded in `_config/feed.penzo.toml`.
- Its sequence number is not older than the installed update's, so an old feed cannot be replayed.
- Each downloaded profile matches the manifest's size and checksum, and follows the profile schema.
- Profiles that need a newer Penzo or schema are skipped.
- Installed updates are verified again each time Penzo starts, and are dropped after Penzo itself
  is upgraded.
- Release links are built from the version number, never taken from the feed.

Saved statement formats still take priority over any profile, so an update never overrides them.

## First-time setup

1. Make a key pair, writing the private key outside the repository:
   `uv run --package penzo python packages/core/scripts/feed/keygen.py feed-2026 ../feed.key`
2. Add the printed line under `[keys]` in `packages/core/src/penzo/_config/feed.penzo.toml`.
3. In the repository settings, turn on Pages with **GitHub Actions** as the source.
4. Create an environment named `feed-signing`. Add the secret `PENZO_FEED_PRIVATE_KEY` (the
   content of the key file) and the variable `PENZO_FEED_KEY_ID` (`feed-2026`).
5. In both `feed-signing` and `github-pages`, allow the `main` branch and `v*` tags. Release runs
   start from the tag.
6. Keep a copy of the private key somewhere safe, then delete the file.

Until a public key is added, the app shows that updates are not set up and makes no requests.

## Replacing the key

Add the new public key beside the old one and release Penzo. Once users have that release, change
the secret and variable to the new key. Remove the old line in a later release. If the private key
leaks, remove its line straight away and release.
