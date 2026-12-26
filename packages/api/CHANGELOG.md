# Changelog

All notable changes to `penzo-api` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- The HTTP API is now its own package, `penzo-api`, with its own version.
- Every route under `/api/v1` now needs the API key, and the greeting example routes are gone.

### Added

- Create, log in to, log out of and recover families, change the password, and manage profiles.
- A setting for the data folder, `PENZO_API_DATA_DIR`.
- Routes that say whether another family or profile can be added on the current plan.

### Security

- Validation errors no longer repeat what was sent, such as passwords.
