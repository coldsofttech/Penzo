# penzo

The core of [Penzo](https://github.com/coldsofttech/Penzo): a Python library to manage a family's
money, with the data encrypted on your own computer. It never prints or exits, so any front end can
use it.

## What it does

- Families with adult and junior profiles, each with its own password.
- Accounts, transactions and transfers, in many currencies and countries.
- Statement imports from CSV and digital PDF files.
- Categories, merchants and notifications.
- CSV and JSON exports.

## Install

```bash
pip install penzo
```

It needs Python 3.11 or newer.

## Quick start

Create a family, then sign in:

```python
from datetime import date

import penzo

with penzo.client() as client:
    # Asha is the admin and must be 18 or over.
    created = client.families.create("Smith", "a-long-password", "Asha", date(1990, 5, 17))
    print(created.recovery_key)  # save it: it is shown only once

    with client.families.login("Smith", "a-long-password") as session:
        print(session.family.name)
```

The data is kept in your user data folder, or in the folder you give `penzo.client()`.

Inside a session, add an account and import a statement:

```python
from penzo.accounts import AccountType
from penzo.countries import Country
from penzo.institutions import Institution
from penzo.money import Currency

account = session.accounts.create(
    "Everyday",
    AccountType.CURRENT,
    Currency.GBP,
    institution=Institution.MONZO,
    country=Country.GB,
)
staged = session.importers.read(account.id, "january.csv")
summary = session.importers.commit(staged)  # nothing is saved until this
```

Money is exact, never a floating point number. Money out is negative and money in is positive.

```python
from penzo import Money
from penzo.money import Currency

price = Money.from_string("19.99", Currency.GBP)
```

## Passwords and recovery

There is no email reset. If you forget the family password, the recovery key lets you set a new
one. **If you lose both, nobody can read the data.**

Profiles control who can do what in Penzo. They are not a security boundary: every profile's
password opens the same family data.

## Free and Pro

Free allows one family on a computer, with 2 adults and 1 junior. Pro add-ons allow more. If Pro
ends, nothing is deleted: one family stays editable and the others become read-only.

## Guides

Start with the [Python guide](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python.md). It covers
[families](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/family/README.md),
[profiles](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/profiles/README.md),
[accounts](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/accounts/README.md),
[transactions](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/transactions/README.md),
[statement imports](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/statements/README.md),
[money](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/money.md),
[exports](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/exports.md) and
[diagnostics](https://github.com/coldsofttech/Penzo/blob/main/packages/core/docs/guides/python/diagnostics.md).

## License

Apache License 2.0. See [LICENSE](https://github.com/coldsofttech/Penzo/blob/main/packages/core/LICENSE).
