# Architecture

How the `penzo` package (`packages/core`) is put together. For using it, see the
[Python guide](guides/python.md); see also [development](development.md), [testing](testing.md),
[security](security.md) and [packaging](packaging.md).

## Overview

`penzo` is the application core. It holds the rules for money, records and families, and keeps data
in local SQLite files: one index, and one encrypted database for each family. It never prints or exits, so any front end can reuse it.

```mermaid
flowchart TB
    A[application] --> C[Client]
    C --> F[Client.families<br/>penzo.families]
    C --> L[Client.license<br/>penzo.licensing]
    C --> FE[Client.feed<br/>penzo.feed]

    F -->|login| SE[FamilySession]
    SE --> FT[signed-in features<br/>profiles, accounts, transactions, importers,<br/>statements, institutions, categories,<br/>merchants, category_rules, notifications]

    C -->|opens, migrates| DB[penzo._db]
    F -->|names, wrapped keys,<br/>sign-in list| IDX[(penzo.db<br/>plain SQLite index)]
    F -->|data key opens,<br/>migrates| DB
    DB --> IDX
    DB --> V[(families/&lt;id&gt;.db<br/>SQLCipher, one per family)]
    FT -->|session| V
    F --> K[penzo._crypto]

    F -->|family limit| AD[penzo.addons]
    L --> AD
    AD -->|entry points| P[installed add-ons]
    P -.->|reads licence| S[(settings.json)]
    FE --> FD[(feed folder)]
```

A dashed line is something an add-on does with the host object Penzo passes it. Core does not read
`settings.json` itself. `penzo.money`, `penzo.data` and `penzo.countries` are shared by the features
above and are left out of the diagram.

### Two kinds of database

- **Index, `penzo.db`**: one per data folder, not encrypted. It holds what is needed before login:
  family names, wrapped keys and the list of profiles that can sign in.
- **Family database, `families/<id>.db`**: one per family, encrypted with SQLCipher. It holds the
  family's records. Profiles of a family share it; there is no separate file per profile.

- **Statement files, `statements/<family id>/<name>`**: the original of each imported statement,
  encrypted with AES-256-GCM under a key derived (HKDF) from the family's data key. Each name is
  random and authenticated, and `statement.original_ref` holds it. The same content is stored once,
  and a file is deleted when no statement uses it. The full export writes the originals back.
  `FamilySession.statements` opens one by its transaction, only for the admin or for someone who
  owns every account it was imported into. Pro's Statements add-on shows it (`statements.open`).

Only `Families` uses the index. Logging in unwraps the family's data key, opens that family's
database and returns a `FamilySession`. The features reach the database through the session, and
logging out wipes the key and closes it.

Names without a leading underscore are public; internal modules, functions and constants start with
one. `import penzo` gives `Client`, `client`, `Money`, `MoneyError`, `diagnostics`, `logs` and
`__version__`. The other
public names are imported from the subpackages without a leading underscore, such as
`penzo.families` or `penzo.accounts`.
Runtime dependencies are SQLAlchemy, Alembic, sqlcipher3, argon2-cffi, cryptography and pdfplumber.
They load when first needed, not when `penzo` is imported.

## Modules

```text
packages/core/src/penzo/
  __init__.py       the top-level public names and the version
  _client/          Client, the entry point, and the host object passed to add-ons
  _db/              data paths, engines, column types and Alembic migrations
  _crypto/          password and recovery key derivation, and key wrapping
  _config/          the data files of the package and the enums built from them
  _engine/          rule matching, rule checks and description cleaning
  _shared/          code the category, merchant and rule packages share
  families/         families: validation, sign-in, sessions, plan limit and storage
  profiles/         profiles: types, ages, slots, archiving and storage
  accounts/         the accounts of the signed-in profile
  transactions/     the transactions of those accounts
  importers/        importing bank statements into accounts
  statements/       the original statement files, kept encrypted
  exports/          the transaction view as CSV, and everything a family entered
  institutions/     who holds or lends the money in an account
  categories/       categories and subcategories
  merchants/        who money was paid to
  rules/            rules that choose a category
  notifications/    what a profile should know about
  money/            Money, currencies and the sign convention
  data/             ids, UTC timestamps, statement dates and soft deletes
  countries/        countries, as used by accounts and institutions
  icons/            the icons a category can show
  feed/             the signed feed of bank profiles and releases
  licensing/        licences that unlock the installed add-ons
  addons/           the add-on contract, discovery and limits
  logs/             redacted log files and the log settings
  diagnostics/      facts about this installation
```

## Who owns what

- **Money**: an amount is a whole number of minor units with a currency code. Exponents come from
  `_config/currencies.penzo.toml`. Arithmetic and comparisons require matching currencies. Money out is
  negative and money in is positive.
- **Data rules**: ids are UUID strings, timestamps are UTC, and a statement date stays a plain date.
- **Soft deletes**: helpers that work on any dataclass with a `deleted_at` field. They return copies
  and never touch the database. A parent and the children deleted with it share one timestamp, so
  they can be restored together.
- **Families**: `Client.families` creates, logs in to and recovers families. `Family` records are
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

- `penzo.db`: a plain SQLite index of family names, their wrapped keys and who can sign in.
- `families/<id>.db`: one SQLCipher database per family.
- `statements/<id>/`: each family's encrypted statement files.
- `settings.json`: settings shared with add-ons.
- `logs/`: the log files.
- `log-settings.json`: what is logged and for how long.
- `feed/`: the feed's own settings and downloaded files.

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

`MoneyError`, `DataError` and `FamilyError` derive from `ValueError`, and `LicenseError` from
`Exception`. The other family errors derive from `FamilyError`, such as `DuplicateFamilyError`,
`FamilyLimitError`, `ReadOnlyFamilyError`, `InvalidCredentialsError`, `TooManyAttemptsError` and
`NotAllowedError`. Database errors other than a duplicate name are not wrapped, so SQLAlchemy and
operating system errors can reach the caller.

## Logging

The package logs to loggers under `penzo`. Importing it writes no files: an application turns the
log files on with `penzo.logs.start()`. They are in `logs/` in the data folder, one JSON object per
line, and what is recognised as sensitive is redacted. The settings in `log-settings.json` choose the
mode (`off`, `errors`, `normal` or `debug`), how many days are kept and the space limit. The mode
applies to Penzo's own loggers; other libraries are heard from warnings up at most.

## Python versions

The package supports Python 3.11 and newer.

## Packaging

See [packaging](packaging.md). Changes are recorded in the [changelog](../CHANGELOG.md).
