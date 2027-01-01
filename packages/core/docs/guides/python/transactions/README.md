# Transactions

`session.transactions` reads and changes the money movements of the signed-in profile's accounts.
Money out is negative and money in is positive, in minor units (pence) of the account's currency.

```python
from datetime import date

from penzo.transactions import TransactionFilter

session.transactions.add(account.id, date(2026, 1, 2), -1250, description="Tesco")

page = session.transactions.list(TransactionFilter(search="tesco"), page=1, page_size=50)
page.total_count, page.items
for total in page.totals:  # one for each currency, never added together
    print(total.currency, total.money_in_minor, total.money_out_minor, total.net_minor)
```

## Pages

| Page | What it covers |
| --- | --- |
| [Find transactions](filtering.md) | Filtering and searching |
| [Transfers](transfers.md) | Between your accounts, currencies, fees and family members |
| [Refunds](refunds.md) | Linking money back to its payment (Pro) |
| [Reports](reports.md) | Money in and out, spending and transfer totals |

## Add many at once

`add_many` adds a list of transactions to one account in one step, which is much faster than calling
`add` for each. All are added, or none. It does not record transfers.

```python
from penzo.transactions import NewTransaction

session.transactions.add_many(
    account.id,
    [NewTransaction(date(2026, 1, 2), -1250, description="Tesco")],
)
```

## Changing

```python
session.transactions.update(transaction.id, category_id=category.id, note="Birthday")
session.transactions.delete(transaction.id)  # hand-added or imported
found = session.transactions.import_of(imported.id)  # file name, rows, balance change
session.transactions.undo_import(imported.id)  # everything from that statement
client.run_addon_action(  # Pro
    "transactions.set-category",
    session,
    {"ids": [first.id, second.id], "category_id": category.id, "merchant": "Tesco"},
)
```

The bulk action takes `category_id`, `merchant` or both, and keeps what you leave out.
An imported transaction's date and amount are locked: changing one raises `LockedValueError`.
Its description can be overridden. `original_description` then holds the statement's wording,
which search still matches and re-imports are checked against; set `description` back to it to
restore it. A category and merchant left out of `add` are filled in from the description,
as they are on import. Removing a category moves its transactions to **Other**.

## Statement history

`session.statements.list(account.id)` returns the account's statements as `StatementRecord`s, the latest period first, each with its `file_name`, `period_start`, `period_end`, `transactions` left and a `transaction_id` to open or undo it by.

`session.statements.open(transaction_id)` returns the original file as a `StatementFile`: its
`file_name`, its `data` and, for your own account, the remembered PDF `password`.

`session.transactions.import_of(transaction_id)` returns an `ImportedStatement`: the `file_name`,
when it was imported (`imported_at`), the `rows` left, how many of those you `edited`, and their
`amount_minor` and `currency`.

## Opening balance

```python
session.accounts.update(account.id, opening_balance_minor=50_000, opening_date=date(2026, 1, 31))
session.accounts.get(account.id).balance_minor  # plus everything dated after 31 January
```

With no opening balance, `balance_minor` is `None`, and `net_minor` and `net_date` give what the
transactions add up to. Both are `None` when there are none.

What a credit card owes is negative. Give both values or neither; pass `None` for both to clear.

## What you get back

All are imported from `penzo.transactions`. They are read-only records.

| Type | What it holds |
| --- | --- |
| `Transaction` | One money movement. See below. |
| `TransactionPage` | `items`, `total_count`, `totals`, `page` and `page_size`. |
| `CurrencyTotals` | `currency`, `money_in_minor`, `money_out_minor`, `count` and `net_minor`. |

| On a `Transaction` | What it holds |
| --- | --- |
| `id`, `account_id`, `account_name` | The transaction and its account. |
| `date`, `amount_minor`, `currency` | When and how much. |
| `description`, `original_description` | The wording shown, and the statement's if you changed it. |
| `merchant`, `category_id`, `category_name`, `note` | What it was for. `merchant` and `note` may be `None`. |
| `imported`, `editable` | Whether it came from a statement, and whether you may change it. |
| `transfer_*`, `fee_id`, `fee_of_id` | See [Transfers](transfers.md). |
| `refund_of_id`, `refund_of_name`, `refund_of_date`, `refunded_minor` | See [Refunds](refunds.md). |

`get(transaction_id)` returns one of your own transactions, and `merchant_names()` the merchants
your transactions name, for a filter list. Both `merchant_names` and the reports take
`everyone=True` for the admin.

## Errors

All are imported from `penzo.transactions`.

| Error | Raised when |
| --- | --- |
| `TransactionError` | A detail is not allowed. |
| `TransactionNotFoundError` | The profile has no such transaction. |
| `TransactionLimitError` | The plan does not include it. |
| `LockedValueError` | An imported value cannot be changed. |
