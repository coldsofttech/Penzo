# Changelog

All notable changes to `penzo-core` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `Money` and `MoneyError` can be imported directly from `penzo`.
- Amounts follow one sign convention: money out is negative, money in is positive, with helpers to tell the direction and convert bank-style amounts.
- New helpers for UUID ids, UTC timestamps and statement dates kept exactly as read.
- Deleting transactions, statements and batches is now reversible: records are marked deleted instead of removed, hidden by default, and can be restored. Deleting a batch can include its statements and transactions.
- Compiled wheels can be built for a release.
- You can create a family with a name and a password through `penzo.client()`. Names are unique regardless of capitals, passwords need at least 12 characters, and the password is stored only in a protected form.
- Free allows one family on a computer. Pro add-ons can allow more, and if Pro ends no family is deleted: one stays editable and the others become read-only.

### Changed

- Your Penzo data file is now updated to the latest layout automatically when it is opened. `penzo-core` now depends on SQLAlchemy and Alembic.

### Fixed

- Opening a new data file from several programs at once no longer fails, and a failed update leaves it unchanged.
- The data file is no longer created in the current folder when the system data folder setting is empty.
- Family names and passwords with accented characters now match however they were typed.
- Invalid money amounts always report a money error, and restoring a deleted batch brings back everything deleted with it.
