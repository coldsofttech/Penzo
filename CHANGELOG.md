# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Removed

- The example `penzo-cli hello` command.

### Added

- Family databases can now hold accounts, statements and transactions, and imported values cannot be changed.
- Penzo has its own logo, app icon, tray icon and installer artwork, in light and dark.
- `penzo-desktop --mode lan`, `tailscale` or `cloudflared` opens Penzo to phones and other computers, and `--qr` makes each device pair first.
- `penzo-desktop --demo` tries the app with temporary data, `--demo data` adds a sample family, and `--browser` is another name for `--no-window`.
- Profile avatars are now a set of 20 icons, and everyone can change their own from Settings.
- `Money` and `MoneyError` can now be imported directly from `penzo`.
- New helpers for UUID ids, UTC timestamps and statement dates kept exactly as read.
- Deleting transactions, statements and batches is now reversible: records are marked deleted instead of removed, hidden by default, and can be restored. Deleting a batch can include its statements and transactions.
- You can create a family with a name and a password. Names are unique regardless of capitals and passwords need 12 to 60 characters.
- Each family's data is encrypted, with a one-time recovery key in case the password is forgotten.
- Each family can have adult and junior profiles. Free allows 2 adults and 1 junior; Pro has no limit.
- Whoever creates a family is its first profile and admin, and every profile needs a date of birth. Each other profile signs in with its own password, starting from a temporary one Penzo generates, and only the admin manages the family.
- The HTTP API can create, log in to and recover families and manage profiles.
- The desktop app has sign-in, a "Who's using Penzo?" profile picker, profile management and settings, and logs out when closed.
- The command that opens the desktop app is now `penzo-desktop`.
- A redesigned desktop app with an icon sidebar, a home screen, light and dark themes and a loading screen.
- Free allows one family on a computer. Pro can keep several families, and if Pro ends no family is deleted: one stays editable and the others become read-only.
- CI, security and release workflows now check and release each package separately.
- New `penzo-addon-api` package: the contract Penzo's licensed add-ons build on, so Pro features can check a licence.

### Changed

- The "Who's using Penzo?" screen is now a split view with smaller, slimmer profile tiles and a short introduction to Penzo. More than three profiles are listed as rows.
- Forms explain missing or short values in Penzo's own style instead of the browser's popup.
- Dates are typed as dd/mm/yyyy or picked from Penzo's own calendar.
- Recovery keys are grouped and capitalised as you type.
- Mandatory fields are marked with an asterisk.
- Password fields have an eye button to show what you typed, in the app and in a browser.
- A plan limit is shown as soon as you choose to add a family or profile, marked with a Pro tag, with a friendlier upgrade message.
- The window and the app now show the Penzo icon.
- Your Penzo data file is now updated to the latest layout automatically when it is opened.
- Relicensed the project from the MIT License to the Apache License 2.0.

### Fixed

- Opening a new data file from several programs at once no longer fails, and a failed update leaves it unchanged.
- The data file is no longer created in the current folder when the system data folder setting is empty.
- Family names and passwords with accented characters now match however they were typed.
- Invalid money amounts always report a money error, and restoring a deleted batch brings back everything deleted with it.
