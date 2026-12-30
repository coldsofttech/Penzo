# penzo-core

The core of Penzo: the building blocks for handling money, in one library that never prints or
exits, so any front end can reuse it.

## What it does

- **Money**: hold an amount in a currency exactly, without the rounding surprises of floating
  point numbers. `Currency` (from `penzo.money`) lists every supported currency, and a code such as
  `"GBP"` works too. Each one has a short form (`.code`, `GBP`) and a full name (`.full_name`,
  `Great British Pound`). `Money.format()` shows an amount with the currency's usual
  separators, such as `1,250.00`, or `1,20,000.00` for INR.
- **One sign convention**: money out is negative and money in is positive. `direction_of`, `outflow`,
  `inflow` and `to_account_sign` (from `penzo.money`) tell you which way money moves and convert
  bank-style amounts, such as a credit-card purchase shown as positive.
- **Plain errors**: a bad amount or an unknown currency is reported as a `MoneyError`, never as a
  raw exception.
- **Ids and dates**: new ids are UUIDs, timestamps are always UTC, and a date read from a statement
  is kept exactly as it was written. Problems are reported as a `DataError`.
- **Families**: create a family with a name and a password. Each family's data is encrypted on your
  computer, and the password is never stored.

## Install

```bash
pip install penzo-core
```

It needs Python 3.11 or newer.

## Use it

```python
from penzo import Money
from penzo.money import Currency

price = Money.from_string("19.99", Currency.GBP)
print(price.to_string())
```

```python
from penzo.data import new_id, parse_statement_date, utc_now

row_id = new_id()
created_at = utc_now()
statement_date = parse_statement_date("2026-01-05")
```

Records are never removed outright; mark them deleted and restore them later:

```python
from penzo.data import active, delete_cascade, mark_deleted, restore

deleted = mark_deleted(row)  # sets deleted_at (UTC)
visible = active([deleted, other])  # deleted records are hidden by default
back = restore(deleted)
batch, statements = delete_cascade(batch, statements)  # one shared timestamp
```

Create a family (the data folder is optional and defaults to your user data folder):

```python
from datetime import date

import penzo

with penzo.client() as client:
    # Asha is the admin and must be 18 or over.
    created = client.families.create("Smith", "a-long-password", "Asha", date(1990, 5, 17))
    print(created.recovery_key)  # save it: it is shown only once

    with client.families.login("smith", "a-long-password") as session:
        print(session.family.name)
```

## Diagnostics

```python
import penzo

print(penzo.diagnostics.run().text)  # versions and health checks, no personal data
penzo.diagnostics.licenses()  # the packages Penzo depends on, with their licences
```

## Profiles

Each person in a family has a profile: an adult, or a junior (under 18). Each needs a date of birth.

```python
with penzo.client() as client:
    with client.families.login("Smith", "a-long-password") as session:
        ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1992, 3, 1))
        temporary = session.profiles.reset_password(ravi.id)  # show it to Ravi once

    with client.families.login("Smith", temporary, ravi.id) as session:
        session.change_password(temporary, "ravis-own-password")
```

Free allows 2 adults and 1 junior; Pro has no limit. Archived profiles do not count.

The first profile is the admin, and the family password is theirs. Each other profile has its own
password, and only the admin can manage profiles, family settings and the recovery key. These rules
are enforced by Penzo: every profile's password opens the same encrypted data.

## Signing in and recovery

There is no email reset. When a family is created you get a recovery key; keep it somewhere safe.
If you forget the password, the key lets you set a new one. **If you lose both, the data cannot be
read by anyone.**

## Families on one computer

Free allows one family on a computer. Pro allows more, each with its own data. If Pro ends, nothing is deleted: you choose one family to keep editing and the others become read-only until Pro returns.

## Learn more

The [Python guide](docs/guides/python.md) shows how to open a client, and links to families, profiles,
accounts and [money](docs/guides/python/money.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).

## Accounts

`session.accounts` holds the signed-in profile's own accounts. Free limits apply per account type.
Current, savings, credit and wallet accounts need a country. Each `Country` has a `.code` (`IN`) and
a `.full_name` (`India`). Others default to the tax region.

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
)  # or any name, such as "Acme"
session.accounts.close(account.id)
```

Each type also has a class, such as `CurrentAccount` or `CreditAccount`, that you can pass to
`session.accounts.create`; see the [account guide](docs/guides/python/accounts/adding.md#account-classes).

To remove a profile that has accounts, say what happens to them:
`session.profiles.remove(profile_id, transfer_accounts_to=other_id)` or `delete_accounts=True`.

## Statement import

Read a CSV or digital PDF statement, check the rows, then save them. Nothing is saved until `commit`, and it saves
every chosen row or none. Rows the account already has are marked as duplicates and left out.

```python
staged = session.importers.read(account.id, "january.csv")
for row in staged.rows:
    print(row.date, row.description, row.amount_minor, row.duplicate, row.problem)
summary = session.importers.commit(staged)
```

Money out is negative and money in is positive, in the currency's smallest unit (pence for GBP).
If Penzo cannot tell which columns to use, `read` raises `MappingRequiredError` with the column
headings; pass `mapping=ColumnMapping(date=..., description=..., amount=...)`. To change what is
saved, replace rows in `staged.rows` with `dataclasses.replace`.

Files can be up to 10 MB. A locked PDF raises `PasswordRequiredError`; pass `password=...`, and
`remember_password=True` to keep it for the account (`has_password` and `forget_password` manage
it). Scanned PDFs are refused. A PDF covering several accounts, such as Monzo's with its Pots, raises
`SectionRequiredError`; pass one of its `sections` as `section=...`. A PDF whose dates have no year
raises `YearRequiredError`; pass `year=...`, the year it ends in.
