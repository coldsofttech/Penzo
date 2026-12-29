# Rows and saving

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
`rows_read`, `needing_attention`, `duplicates`, `saved` and `balance_check`, a `BalanceCheck` that
compares each running balance in the file with the one before it and the amounts between them; its
`status` is `passed`, `failed` (with `line` and `difference_minor`), `incomplete` or `not_checked`.
Warning about it needs Pro: without it the status is `locked`. To check rows under review before
saving, call `session.importers.check_balances(rows, invert=...)`.
Choosing several files at once also needs Pro; `session.importers.can_import_several()` says whether
the plan includes it. Read and save them one at a time, so rows repeated across files are flagged. The imported date, description and
amount cannot be changed afterwards.

For a progress bar or a Cancel button, pass `progress`, called with the rows saved and the total,
and `cancelled`, a function returning `True` to stop.

`session.importers.suggest_account(data)` returns the ID of the account whose number appears in
the file, or `None` if none or several do. It also returns `None` for a locked PDF.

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

`read` and `commit` also raise the [account errors](../accounts/limits.md) for an account that is
missing or read-only.
