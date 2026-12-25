# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `Money` and `MoneyError` can now be imported directly from `penzo`.
- New helpers for UUID ids, UTC timestamps and statement dates kept exactly as read.
- Deleting transactions, statements and batches is now reversible: records are marked deleted instead of removed, hidden by default, and can be restored. Deleting a batch can include its statements and transactions.
- You can create a family with a name and a password. Names are unique regardless of capitals, passwords need at least 12 characters, and the password is stored only in a protected form.
- Free allows one family on a computer. Pro can keep several families, and if Pro ends no family is deleted: one stays editable and the others become read-only.
- CI, security and release workflows now check and release each package separately.
- New `penzo-addon-api` package: the contract Penzo's licensed add-ons build on, so Pro features can check a licence.

### Changed

- Your Penzo data file is now updated to the latest layout automatically when it is opened.
- Relicensed the project from the MIT License to the Apache License 2.0.

### Fixed

- Opening a new data file from several programs at once no longer fails, and a failed update leaves it unchanged.
- The data file is no longer created in the current folder when the system data folder setting is empty.
- Family names and passwords with accented characters now match however they were typed.
- Invalid money amounts always report a money error, and restoring a deleted batch brings back everything deleted with it.
