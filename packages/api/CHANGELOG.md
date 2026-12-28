# Changelog

All notable changes to `penzo-api` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- The HTTP API is now its own package, `penzo-api`, with its own version.
- Every route under `/api/v1` now needs the API key, and the greeting example routes are gone.

### Added

- `/api/v1/feed` routes to check for and install bank profile updates.
- The OpenAPI document is published with the package's documentation.
- The admin can list every profile's accounts with `everyone=true`, and accounts include their `profile_id`.
- Endpoints to list institutions and for the admin to add, change and delete them, and endpoints to review names waiting for approval. An account's `bank` field is now `institution`.
- Endpoints to list notifications and mark them as read.
- Accounts and institutions take any ISO country code, listed by `/api/v1/countries`.
- Accounts accept and return their account number, sort code, IFSC, routing number, card ending and email.
- Routes for accounts and currencies. Removing a profile that has accounts needs `transfer_accounts_to` or `delete_accounts`.
- Create, log in to, log out of and recover families, change the password, and manage profiles.
- A setting for the data folder, `PENZO_API_DATA_DIR`.
- Routes that say whether another family or profile can be added on the current plan.

### Security

- Validation errors no longer repeat what was sent, such as passwords.
