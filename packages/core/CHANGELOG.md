# Changelog

All notable changes to `penzo-core` are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

- `statements.list()` returns the statements imported into an account.
- `transactions.import_of()`, `transactions.undo_import()` and `ImportSummary.transaction_id`; deleting a statement's last transaction deletes its kept file.
- You can delete a single imported transaction, without removing the rest of its statement.
- Imported statements are kept as encrypted copies and included in the full family export; transactions have `has_statement`.
- `transactions.merchant_spending()`, `merchant` on `transactions.spending()` and `account_id` on `transactions.money()`.
- Add-on hooks: `session.addon_data()`, `transactions.daily_totals()` and the `multi_currency_accounts` add-on method.
- Pro: `accounts.set_currencies()`, `Account.other_currencies`, and a `currency` for transactions and statement imports.

### Added

- `penzo.addons` lets an app offer itself for sharing: `set_sharing_host`, `sharing_host`, `SharingHost` and `SharedServer`.
- `category_rules` takes `conditions`, `actions` and `enabled`, and gains `reorder`.
- Transactions have `reason` and `needs_review`.
- `penzo.diagnostics.run()` and `licenses()`, and `Client.diagnostics()`.
- `days_left` and `notice` on the licence status, and `license.dismiss_notice()`.
- `penzo.exports`: the transaction view as a table or CSV, and a zip of everything the family entered, as CSV or JSON files.
- An `export` notification kind, added with `notifications.add_export`.
- `month_start_day` and `set_month_start_day` on the session.
- `week_start_day` and `set_week_start_day` on the session, and `category_id` on `transactions.money()`. Money by month follows the month start day.
- `transfer_fee_minor` and `transfer_rate` on transfers between currencies. The fee also has its own linked entry (`fee_id`, `fee_of_id`), left out of balances and totals.
- A family main currency: `main_currency` and `set_main_currency` on the session, and `TaxRegion.currency`.
- Imported descriptions can be overridden; `original_description` keeps the statement's wording.
- Accounts with no opening balance report the net of their transactions.
- Filter transactions by money in or out, uncategorised or no merchant.
- Transfers between profiles, once the admin allows them: `set_family_transfers` and `accounts.transfer_targets`.
- Transfers between accounts: `add` and `update` record and link both sides, and totals leave them out.
- Licensed add-ons can supply their own categorisation rules, and have changed categories remembered for later transactions, and repeating payments filed as subscriptions.
- A free Refunds income category.
- Transaction search matches category, account, bank, types, profile, currency, amount and date, and every word of the search.
- `session.transactions`: list with search, filters and totals, add, edit and delete by hand, and Pro's bulk category change. Add-ons unlock it with `bulk_category_change()`.
- Imports fill in category and merchant; accounts take an opening balance and report a current one.
- Signed feed of bank profile updates and new releases (`client.feed`).
- `session.accounts.list(everyone=True)` lets the family admin read every profile's accounts.
- `AccountType` members have `code` and `full_name`.
- Per-country rules for account numbers and bank codes, checked on add and edit, and `identifier_rules()` to read them.
- The family admin can add, change and delete custom institutions (`session.institutions`), and review names typed on accounts: list pending ones, then approve, merge or dismiss them.
- Notifications for each profile (`session.notifications`), with read and resolved state.
- Profiles and accounts are imported from `penzo.profiles` and `penzo.accounts`.
- `Currency` in `penzo.money` lists every supported currency, for use in place of code strings, with its short (`.code`) and full (`.full_name`) forms and default separators.
- Each `Institution` has `.countries`, the countries it is offered in.
- Each `InstitutionKind` has `.code` and `.full_name`.
- Each `NotificationKind` has `.code` and `.full_name`.
- Each `TaxRegion` has `.code`, `.full_name` and `.country`.
- Each `Avatar` has a short (`.code`) and full (`.full_name`) form.
- `Money.format()` shows an amount with its currency's separators, such as `1,250.00`.
- `Institution` in `penzo.institutions` lists well known banks and companies, each with its kind. An account's `institution` can also be any other name.
- Add accounts from `CurrentAccount`, `SavingsAccount`, `CreditAccount` and other classes, one per account type. The credit card or finance type is `credit`.
- Current, savings, credit and wallet accounts now need an institution, both when added and when changed.
- Accounts can hold an account number, sort code, IFSC, routing number, card ending or wallet email. Full card numbers are not stored.
- Digital wallets such as PayPal and Wise have their own account type, `wallet`, in place of a PayPal type.
- `Country` in `penzo.countries` lists every ISO country, with its short (`.code`) and full (`.full_name`) forms. Accounts have one, required for current, savings, credit and wallet accounts.
- Private accounts per profile (`session.accounts`) with Free limits. Removing a profile that has accounts now needs `transfer_accounts_to` or `delete_accounts`. Add-ons can raise limits with `account_limit`, and `currency_codes()` lists currencies.
- `Money` and `MoneyError` can be imported directly from `penzo`.
- You can ask whether the plan has room for another family or profile before creating one.
- Amounts follow one sign convention: money out is negative, money in is positive, with helpers to tell the direction and convert bank-style amounts.
- New helpers for UUID ids, UTC timestamps and statement dates kept exactly as read.
- Deleting transactions, statements and batches is now reversible: records are marked deleted instead of removed, hidden by default, and can be restored. Deleting a batch can include its statements and transactions.
- Compiled wheels can be built for a release.
- You can create a family with a name and a password through `penzo.client()`. Names are unique regardless of capitals and passwords need 12 to 60 characters.
- Each family's data is encrypted. Log in with the password, change the password, or reset it with a one-time recovery key. Repeated wrong attempts are slowed down.
- Add adult and junior profiles to a family, with 20 built-in avatars (`Avatar`), tax regions, ages, archiving and junior to adult conversion. Free allows 2 adults and 1 junior.
- Free allows one family on a computer. Pro add-ons can allow more, and if Pro ends no family is deleted: one stays editable and the others become read-only.

### Changed

- Creating, changing and applying category rules needs Pro.
- `categories.delete` takes `into`, and moves a removed subcategory’s transactions to its category.
- `client.family` is now `client.families`, and the `penzo.family` package is now `penzo.families`.
- Statement profiles for Pro banks, such as Starling and Santander, now come with Pro. Add-ons can supply bank profiles.
- `penzo.client()` now takes a data folder, and data is updated to the latest layout when opened. `penzo-core` depends on SQLAlchemy, Alembic, SQLCipher, argon2-cffi and cryptography.

### Fixed

- More NatWest current account PDF layouts now import.
- PDF rows that wrap over several lines no longer lose or mix up transactions.
- PDF statements with a side panel beside the table, or with dates like `1-Apr`, now import.
- HDFC credit card PDF statements that show a time beside each date now import.
- HDFC savings account PDF statements now import, with whole descriptions across pages.
- Axis savings account PDF statements now import, with each description on its own transaction.
- `Money.format()` groups INR in lakhs; `Currency.digit_groups` says how.
- Compiled wheels can create and open families.
- Opening a new data file from several programs at once no longer fails, and a failed update leaves it unchanged.
- The data file is no longer created in the current folder when the system data folder setting is empty.
- Family names and passwords with accented characters now match however they were typed.
- Invalid money amounts always report a money error, and restoring a deleted batch brings back everything deleted with it.
