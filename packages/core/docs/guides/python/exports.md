# Exports

`penzo.exports` writes out what a family has entered. Each function takes a signed-in `session`
(see [Families and sign-in](family/README.md)).

> **Exported files are not encrypted.** Anyone who can open one can read it, so keep it somewhere
> safe.

## Everything at once

```python
from pathlib import Path

from penzo.exports import full_export, profile_export

export = full_export(session)  # the whole family, admin only, as CSV files in a zip
mine = profile_export(session, "json")  # only what the signed-in profile entered
Path(export.file_name).write_bytes(export.content)
```

| Function | Who | Holds |
| --- | --- | --- |
| `full_export` | The family admin | Everything the family entered |
| `profile_export` | Any signed-in profile | That profile's details, accounts, transactions, statements, regular payments, and the banks, merchants, categories and rules only it uses |

The file format is `"csv"` (the default) or `"json"`, and anything else raises `ValueError`.
`full_export` raises `NotAllowedError` for a profile that is not the admin.

The zip holds one file for each kind of record with entries, the original statements under
`statements/`, and `manifest.json` with the counts. Sign-in details, passwords, deleted records and
what Penzo ships with are left out.

Both return an `ExportFile`: `file_name`, `media_type` and `content` (bytes). `as_dict()` gives it
with the content in base64, ready to send as JSON.

## Transactions as a table

```python
from penzo.exports import to_csv, transaction_table

table = transaction_table(session, {"sort": "date", "descending": True})
content = to_csv(table.headers, table.rows)
```

The request may hold `filters`, `columns`, `sort`, `descending` and, for the admin, `everyone`. A
filter or sort that is not allowed raises `TransactionError`.

An `ExportTable` has `keys`, `headers`, `rows` and `totals`. Each total is
`(currency, money in, money out)`, with both amounts positive.

## Regular payments and income

These need the regular payments add-on (see [Add-ons](addons.md)), and raise `NotAllowedError`
without it.

```python
from penzo.exports import regular_payment_tables, regular_payments_csv

content = regular_payments_csv(session, {})  # both lists in one CSV, as bytes
tables = regular_payment_tables(session, {})  # two (title, ExportTable) pairs
```

Pass `{"ids": [...]}` to include only those, in the order given.

## Writing your own files

`to_csv(headers, rows)` returns UTF-8 CSV that Excel reads correctly. `safe_cell(value)` returns a
value that a spreadsheet will not run as a formula; `to_csv` already applies it to every cell.
