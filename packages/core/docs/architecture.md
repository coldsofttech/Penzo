# Architecture

How the `penzo` package (`packages/core`) is put together. For using it, see the
[Python guide](guides/python.md); see also [development](development.md), [testing](testing.md),
[security](security.md) and [packaging](packaging.md).

## Overview

`penzo` is the application core. It holds the rules for money, records and families, and keeps data
in one local SQLite file. It never prints or exits, so any front end can reuse it.

```mermaid
flowchart TB
    A[application] --> C[Client]
    C --> F[penzo.family]
    F --> D[(SQLite file)]
    C -->|opens, migrates| DB[penzo._db]
    DB --> D
    F -->|family limit| AD[penzo.addons]
    AD -->|entry points| P[installed add-ons]
    P -.->|reads licence| S[(settings.json)]
    A --> M[penzo.money]
    A --> DT[penzo.data]
    F --> DT
```

A dashed line is something an add-on does with the host object Penzo passes it. Core does not read
`settings.json` itself.

Names without a leading underscore are public; internal modules, functions and constants start with
one. `import penzo` gives `Client`, `client`, `Money`, `MoneyError` and `__version__`. The other
public names are imported from `penzo.money`, `penzo.data`, `penzo.family` and `penzo.addons`.
Runtime dependencies are SQLAlchemy and Alembic, which load when a client is created, not when
`penzo` is imported.

## Modules

```text
packages/core/src/penzo/
  __init__.py       the top-level public names and the version
  _client/          Client, the entry point, and the host object passed to add-ons
  _db/              data paths, engines, column types and Alembic migrations
  _crypto/          password and recovery key derivation, and key wrapping
  money/            Money, currencies and the sign convention
  data/             ids, UTC timestamps, statement dates and soft deletes
  family/           families: validation, sign-in, sessions, plan limit and storage
    profiles/       profiles: types, ages, slots, archiving and storage
  addons/           the add-on contract, discovery and limits
```

## Who owns what

- **Money**: an amount is a whole number of minor units with a currency code. Exponents come from
  `_config/currencies.penzo.toml`. Arithmetic and comparisons require matching currencies. Money out is
  negative and money in is positive.
- **Data rules**: ids are UUID strings, timestamps are UTC, and a statement date stays a plain date.
- **Soft deletes**: helpers that work on any dataclass with a `deleted_at` field. They return copies
  and never touch the database. A parent and the children deleted with it share one timestamp, so
  they can be restored together.
- **Families**: `Client.family` creates, logs in to and recovers families. `Family` records are
  immutable and never carry keys.

## The data folder

Unless a path is given, it is:

| System  | Path                                                           |
|---------|----------------------------------------------------------------|
| Windows | `%LOCALAPPDATA%\ColdSoft Technologies\Penzo\`                  |
| macOS   | `~/Library/Application Support/ColdSoft Technologies/Penzo/`   |
| Linux   | `$XDG_DATA_HOME/ColdSoft Technologies/Penzo/`                  |

An empty or relative environment value is ignored, and the usual folder under the home directory is
used. It holds:

- `penzo.db`: a plain SQLite index of family names and their wrapped keys.
- `families/<id>.db`: one SQLCipher database per family.
- `settings.json`: settings shared with add-ons.

Each family has a random 256-bit data key. It is stored twice, each time encrypted with AES-256-GCM:
under an Argon2id key from the password, and under a key from the recovery key. Changing the
password rewrites only the first.

Opening a client upgrades the index, and logging in to a family upgrades its database:

- Each upgrade runs in one `BEGIN IMMEDIATE` transaction, so processes opening the same file take
  turns and a failed migration leaves it unchanged.
- A connection waits up to 30 seconds for another writer.
- New folders and database files are created for their owner only (on Windows, the folder's access
  rules apply instead).

Index migrations live in `_db/_migrations/versions/`, family database migrations in
`_db/_vault_migrations/versions/`. A new table needs its row class imported in the matching
`env.py`.

## Add-ons and plan limits

A paid package registers a class under the `penzo.addons` entry-point group. It is constructed with
a host object and answers `family_limit()`.

- Free allows one active family. The highest limit from any add-on applies, and `None` means no
  limit.
- An add-on that fails to load or answer is logged and skipped, so the Free limit still works.
- Add-ons are loaded once per `Families` instance.
- When the limit drops, nothing is deleted. The primary family, then the oldest, stay writable;
  `is_read_only` reports the rest.

The host object provides the settings file path (beside the database) and the licensing hooks that
`penzo-addon-api` expects. Core does not depend on that package.

## Errors

`MoneyError`, `DataError` and `FamilyError` derive from `ValueError`. `FamilyError` has
`DuplicateFamilyError`, `FamilyLimitError` and `ReadOnlyFamilyError` below it; core does not raise the last one yet. Database errors other
than a duplicate name are not wrapped, so SQLAlchemy and operating system errors can reach the
caller.

## Logging

The package logs add-on problems to loggers under `penzo.addons` and configures no handlers.

## Python versions

The package supports Python 3.11 and newer.

## Packaging

See [packaging](packaging.md). Changes are recorded in the [changelog](../CHANGELOG.md).
