# Changelog

All notable changes to `penzo-desktop` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- The desktop app is now its own package, `penzo-desktop`, with its own version.
- The command that opens the desktop app is now `penzo-desktop`.

### Added

- `penzo-desktop --mode lan`, `tailscale` or `cloudflared` opens Penzo to phones and other computers, and `--qr` makes each device pair first.
- Create a family, sign in, reset a forgotten password with a recovery key, and log out.
- A profile picker, profile management and settings. Closing the window logs out.
