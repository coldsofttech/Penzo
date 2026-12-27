# Import statements

`session.importers` reads a CSV or digital PDF bank statement into one of the signed-in profile's
[accounts](accounts/README.md). Reading saves nothing: you get the rows back to check, then
`commit` saves them.

## Read, check and save

This example follows on from [Add accounts](accounts/adding.md).

```python
import penzo
from penzo.accounts import AccountType
from penzo.countries import Country
from penzo.institutions import Institution
from penzo.money import Currency

statement = b"""Date,Type,Description,Paid out,Paid in,Balance
01 Sep 25,,BALANCE BROUGHT FORWARD,,,450.20
02 Sep 25,DD,COUNCIL TAX,142.00,,308.20
05 Sep 25,CR,SALARY,,2100.00,2408.20
"""

with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.create(
            "Bills",
            AccountType.CURRENT,
            Currency.GBP,
            institution=Institution.HSBC,
            country=Country.GB,
        )

        staged = session.importers.read(account.id, statement, file_name="september.csv")
        for row in staged.rows:
            print(row.date, row.description, row.amount_minor)

        summary = session.importers.commit(staged)
        print(summary.saved)  # 2
```

`source` is the file's contents as `bytes`, with `file_name`, or its path. A file may be up to
10 MB and 20,000 rows, and a PDF up to 200 pages. Whether it is a CSV or a PDF is worked out from
its contents.

## PDF statements

A PDF is read in the same way as a CSV. It has to be a digital PDF, as downloaded from the bank:
a scanned image cannot be read.

A large PDF takes a while, so `read` takes `progress`, called with the pages read so far and the
total, and `cancelled`, a function returning `True` to stop.

### Locked PDFs

A locked PDF raises `PasswordRequiredError`, both when no password is given and when the one given
is wrong. Read again with `password`. With `remember_password=True`, a password that opens the file
is kept for the account and tried the next time.

```python
from penzo.importers import PasswordRequiredError

try:
    staged = session.importers.read(account.id, "september.pdf")
except PasswordRequiredError:
    staged = session.importers.read(
        account.id, "september.pdf", password=typed_by_user, remember_password=True
    )

print(session.importers.has_password(account.id))  # True
session.importers.forget_password(account.id)
```

A remembered password is also forgotten when its account is removed.

### Dates without a year

A date such as `12 Jan` takes its year from the latest full date in the file. If the file has none,
`read` raises `YearRequiredError`; call it again with `year`, the year the statement ends in:

```python
try:
    staged = session.importers.read(account.id, "statement.pdf")
except YearRequiredError:
    staged = session.importers.read(account.id, "statement.pdf", year=2025)
```

### PDFs covering several accounts

Some statements cover more than one account, such as a personal account, a joint account and pots.
If more than one has transactions, `read` raises `SectionRequiredError`, whose `sections` are their
names. Read again with the one that belongs to this account.

```python
from penzo.importers import SectionRequiredError

try:
    staged = session.importers.read(account.id, "statement.pdf")
except SectionRequiredError as error:
    print(error.sections)  # the names to choose from
    staged = session.importers.read(account.id, "statement.pdf", section=error.sections[0])
```

## How columns are worked out

`read` takes the first of these that applies:

1. The `mapping` you give it, such as a [saved format](#saved-formats)'s.
2. The layout Penzo knows for the account's bank.
3. The headings, when the date, description and amount are recognised.

Otherwise it raises `MappingRequiredError`, which has the file's `columns` and a `sample` of its
rows. Build a `ColumnMapping` from them and read again.

```python
from penzo.importers import ColumnMapping, MappingRequiredError

try:
    staged = session.importers.read(account.id, data, file_name="export.csv")
except MappingRequiredError as error:
    print(error.columns)  # ['When', 'What', 'How much']
    mapping = ColumnMapping(date="When", description="What", amount="How much")
    staged = session.importers.read(account.id, data, file_name="export.csv", mapping=mapping)
```

| On a `ColumnMapping` | What it holds |
| --- | --- |
| `date`, `description` | The columns' headings. Both are needed. |
| `amount` | One column with money in and out. Give this, or `debit` and `credit`. |
| `debit`, `credit` | Money out and money in, in their own columns. |
| `balance`, `transaction_id` | The running balance and the bank's ID, if the file has them. |
| `flag`, `credit_values` | A column such as `Dr`/`Cr`, and what it holds for money in. |
| `date_format`, `decimal` | A `strptime` format and `"."` or `","`. Worked out when not given. |
| `invert` | Flips the sign of `amount`, for files that show spending as positive. |
| `fill_dates` | A row with no date takes the date of the row above. |

`StagedImport` also has `file_type`, `"csv"` or `"pdf"`, and `sample`, the file's first rows as
text, to check the columns against.

### Banks with a known layout

| Country | Banks |
| --- | --- |
| UK | American Express, Barclaycard, Barclays, Capital One, Chase, Halifax, HSBC, Ikano, Lloyds, MBNA, Monzo, Nationwide, NatWest, Revolut, Santander, Starling |
| India | American Express, Axis, HDFC, ICICI, Kotak, SBI |
| US | American Express, Bank of America, Capital One, Chase, Citi, Wells Fargo |

Not every account type is covered for every bank, and banks change their exports. These layouts
have not been checked against real statements, and Chase UK's is a guess. Always check the rows
before saving. A file with no heading row, as Wells Fargo's has, gets the headings `Date`,
`Amount`, `Marker`, `Check number` and `Description`.

## The rows

Money out is negative and money in positive, in the currency's minor units, such as pence.

| On an `ImportRow` | What it holds |
| --- | --- |
| `date`, `description`, `amount_minor` | The transaction. |
| `balance_minor` | The balance after it, or `None`. |
| `include` | Whether `commit` saves it. |
| `problem` | Why it could not be read, or `None`. Such a row starts left out. |
| `duplicate` | The account already has it. |
| `blocked` | The account has it under the same bank ID, date and amount, so it cannot be saved. |

Rows cannot be changed in place. Use `dataclasses.replace` and put them back:

```python
from dataclasses import replace

rows = list(staged.rows)
rows[0] = replace(rows[0], description="Council tax", include=True)
staged = replace(staged, rows=tuple(rows))
```

## Saving

`commit` saves the rows marked `include`, all of them or none, and returns an `ImportSummary`:
`rows_read`, `needing_attention`, `duplicates`, `saved` and `balance_check`. The balance check
compares each running balance in the file with the one before it and the amounts between them; its
`status` is `passed`, `failed` (with `line` and `difference_minor`), `incomplete` or `not_checked`.
Warning about it needs Pro: without it the status is `locked`. To check rows under review before
saving, call `family.importers.check_balances(rows, invert=...)`.
Choosing several files at once also needs Pro; `family.importers.can_import_several()` says whether
the plan includes it. Read and save them one at a time, so rows repeated across files are flagged.
Choosing several files at once also needs Pro; `family.importers.can_import_several()` says whether
the plan includes it. Read and save them one at a time, so rows repeated across files are flagged. The imported date, description and
amount cannot be changed afterwards.

For a progress bar or a Cancel button, pass `progress`, called with the rows saved and the total,
and `cancelled`, a function returning `True` to stop.

`session.importers.suggest_account(data)` returns the ID of the account whose number appears in
the file, or `None` if none or several do. It also returns `None` for a locked PDF.

## Saved formats

A saved format keeps a mapping so the family sets a bank's columns up once. It can be for one
bank, one account type, both or neither.

```python
formats = session.importers.formats
staged = session.importers.read(account.id, statement, file_name="september.csv")

saved = formats.save(
    account.id,
    "HSBC current",
    staged.mapping,
    staged.columns,
    institution="HSBC",
    account_type="current",
)
print([f.name for f in formats.list(account.id)])  # those that suit this account

statement_format = formats.list(account.id)[0]
staged = session.importers.read(
    account.id, statement, file_name="september.csv", mapping=statement_format.mapping
)
formats.rename(saved.id, "HSBC bills")
formats.delete(saved.id)
```

A format is for CSV files unless you save it with `file_type="pdf"`, and its `file_type` says
which. `list` returns both kinds, so offer only those matching the file.

`read` does not pick a saved format by itself: pass its `mapping`. Juniors can use formats but
not create them, and only a format's creator or the admin can change or delete it. `formats.all()`
lists every format, for the admin, and `formats.can_save()` says whether this profile may save.

## Errors

All are imported from `penzo.importers`.

| Error | Raised when |
| --- | --- |
| `StatementError` | A file cannot be read or saved, or a format is not allowed. |
| `MappingRequiredError` | The columns or dates cannot be worked out. A `StatementError`. |
| `PasswordRequiredError` | A PDF is locked and no password opens it. A `StatementError`. |
| `YearRequiredError` | A PDF's dates have no year and `year` is not given. A `StatementError`. |
| `SectionRequiredError` | A PDF covers several accounts and `section` names none. A `StatementError`. |
| `ImportCancelledError` | `cancelled` returned `True`. Nothing is saved. A `StatementError`. |

`read` and `commit` also raise the [account errors](accounts/limits.md) for an account that is
missing or read-only.
