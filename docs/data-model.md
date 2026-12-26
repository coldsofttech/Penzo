# Data model

Each family has its own encrypted database. Its schema is changed only by the Alembic migrations in
`penzo/_db/_vault_migrations`, which run when the database is opened. Every plan has the same schema.

## Ledger tables

| Table | Holds |
|---|---|
| `institution` | An institution the family's admin added to the shipped list |
| `account` | A bank, card, cash or other account owned by a profile |
| `import_batch` | One import, undone as a whole |
| `statement` | An imported file for an account and period |
| `txn` | A money movement: date, description, amount and currency |
| `txn_line` | How a transaction's amount is divided (one line for now) |

Money is stored as integer minor units with a currency code. Money out is negative.
Accounts, batches, statements and transactions are soft deleted.

An account belongs to one profile. Its `country` (an ISO 3166-1 code, such as `GB`) is where it is held,
not where the owner pays tax. `held_since` is set when an account is transferred to another
profile; plan limits use it, else `created_at`, to decide which accounts stay editable.

## Locked values

A transaction that belongs to a statement is imported. A database trigger rejects changes to its id,
account, statement, date, description, amount and currency. Manual transactions can be edited.

A migration that rebuilds `txn` (Alembic batch mode) drops the trigger, so it must create it again.

## Adding V2 and V3 features

- V2 (mortgage, loan, BNPL plan, lent item) and V3 (holding, value entry, wealth entry, rule pack,
  notification) each add their own tables.
- They connect to a transaction through a separate link table that references `txn.id`.
- They add no columns to the tables above and never change stored source values.
