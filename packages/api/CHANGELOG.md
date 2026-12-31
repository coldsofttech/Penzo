# Changelog

All notable changes to `penzo-api` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

- `GET /accounts/{id}/statements`.
- `GET /transactions/{id}/import`, and `transaction_id` in an import's result.
- `DELETE /transactions/{id}` also deletes imported transactions.
- Imports accept the statement file as `content`, and transactions report `has_statement`.
- `GET /transactions/spending/merchants`, `merchant` on `GET /transactions/spending` and `account_id` on `GET /transactions/money`.
- `penzo_api` offers `create_router`, `get_settings`, `is_upload` and `MAX_UPLOAD_BYTES` to apps that host the API themselves.

- Pro: `PUT /accounts/{id}/currencies`, `other_currencies` on accounts, and `currency` fields on transactions, imports and refund candidates.

### Added

- `end_session` signs out the session of a token.
- Category rules accept `conditions`, `actions` and `enabled`; transactions return `reason` and `needs_review`.
- `GET /diagnostics`, `POST /license/notice/dismiss`, and `days_left` and `notice` on `GET /license`.
- Export the transaction view as CSV (`/exports/transactions`) and the family's data (`/exports/family`, admin, as CSV or JSON with `file_format`).
- `create_export_router`, for a host with a save dialog to export to a file in the background.
- `PUT /session/month-start-day`, and `month_start_day` on the session.
- `PUT /session/week-start-day`, `week_start_day` on the session, and `category_id` on `GET /transactions/money`.
- Transactions accept and report `transfer_fee_minor` and `transfer_rate`, and report `fee_id` and `fee_of_id`.
- The session reports `main_currency`; `PUT /session/main-currency` sets it (admin).
- Transactions report `original_description`, and an imported description can be changed.
- Accounts with no opening balance report the net of their transactions.
- `GET /transactions` filters by `direction`, `uncategorised` and `no_merchant`.
- Routes to allow transfers between family members and to list the accounts that can receive them.
- Transactions can be added and changed as transfers between accounts, and report the other side.
- `/api/v1/transactions` routes to list, add, change and delete transactions, and opening and current balances on accounts.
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

### Changed

- Removing a category accepts `into`, the category that takes its transactions.
- The HTTP API is now its own package, `penzo-api`, with its own version.
- Every route under `/api/v1` now needs the API key, and the greeting example routes are gone.

### Security

- Validation errors no longer repeat what was sent, such as passwords.

### Fixed

- A staged statement reports `digit_groups`, so INR is grouped in lakhs.
