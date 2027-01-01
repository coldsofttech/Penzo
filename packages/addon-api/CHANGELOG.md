# Changelog

All notable changes to `penzo-addon-api` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2027-01-01

### Added

- Base errors for add-ons to derive from, with a message and an optional hint for the user.
- Licensing adapters that tell an add-on whether paid features are enabled and which licences are revoked.
- A settings store that all add-ons share, so a bundle's licence is set once.
