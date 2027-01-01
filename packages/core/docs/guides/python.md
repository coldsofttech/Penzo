# Python guide

Everything an application needs is public in the `penzo` package, so you can build on it without
reaching into anything that starts with an underscore. Nothing here prints or exits; problems are
raised as exceptions. An invalid ID, time or
date raises `penzo.data.DataError`, which is a `ValueError`.

## Installation

`penzo` needs Python 3.11 or newer. It is not published to PyPI yet. To use it from source:

```bash
cd packages/core
uv sync
```

## Client

Everything starts with a client. `penzo.client()` opens your data folder and brings it up to date.
Use it as a context manager, or call `close()`, which also logs out every family.

```python
import penzo

with penzo.client() as client:
    client.families.list()  # your families, oldest first
```

The folder is optional. Without a path, the client uses your user data folder (see
[architecture](../architecture.md#the-data-folder)). Pass one to keep the data somewhere else, for
example to try things out without touching your real data. A relative path starts from the folder
you run your script in.

```python
with penzo.client("penzo-data") as client:  # keeps everything in ./penzo-data
    client.families.list()
```

| On a `Client` | What it does |
| --- | --- |
| `families` | Creates, logs in to and manages families. |
| `license` | Unlocks installed add-ons. See [Licensing](python/licensing.md). |
| `feed` | Updates bank layouts. See [Feed](python/feed.md). |
| `diagnostics()` | Describes this installation. See [Diagnostics](python/diagnostics.md). |
| `log_settings()`, `set_log_settings()` | Reads and saves the log settings. See [Logs](python/logs.md). |
| `close()` | Logs out every family and closes the data. |

A problem with a database file can raise SQLAlchemy or operating system errors.

## Guides

See [Versions and compatibility](python/versioning.md) for what you can rely on between releases.

Read the first three in order, as their examples follow on from each other.

| Guide | What it covers | Import from |
| --- | --- | --- |
| [Families and sign-in](python/family/README.md) | Creating a family, signing in, passwords and recovery | `penzo.families` |
| [Profiles](python/profiles/README.md) | Adults and juniors, member sign-in, archiving and removing | `penzo.profiles` |
| [Accounts](python/accounts/README.md) | Account types and classes, account numbers and plan limits | `penzo.accounts` |
| [Institutions](python/institutions/README.md) | Known banks and companies, and adding your own | `penzo.institutions` |
| [Statements](python/statements/README.md) | Importing CSV and PDF bank statements, and saved formats | `penzo.importers` |
| [Transactions](python/transactions/README.md) | Listing, adding and changing transactions, transfers, refunds, reports and opening balances | `penzo.transactions` |
| [Exports](python/exports.md) | Exporting a family, a profile, transactions and regular payments as files | `penzo.exports` |
| [Categories](python/categories.md) | Categories and icons | `penzo.categories`, `penzo.icons` |
| [Merchants](python/merchants.md) | Shipped merchants and your own, types and regions | `penzo.merchants` |
| [Rules](python/rules.md) | Rules and how a category is chosen | `penzo.rules` |
| [Notifications](python/notifications.md) | What needs the signed-in profile's attention | `penzo.notifications` |
| [Diagnostics](python/diagnostics.md) | Installation checks and third-party licences. Needs no family | `penzo.diagnostics` |
| [Logs](python/logs.md) | Log files and their settings. Needs no family | `penzo.logs` |
| [Feed](python/feed.md) | Bank layout updates and new releases. Needs no family | `penzo.feed` |
| [Licensing](python/licensing.md) | Unlocking installed add-ons | `penzo.licensing` |
| [Add-ons](python/addons.md) | Getting and installing the Pro add-on packages | `penzo.licensing` |
| [Countries](python/countries.md) | Country codes and names. Needs no family | `penzo.countries` |
| [Money](python/money.md) | Currencies, amounts and money in and out. Needs no family | `penzo.money` |
