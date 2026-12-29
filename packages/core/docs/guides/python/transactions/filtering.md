# Find transactions

## Filtering

A field you leave out does not filter.

```python
TransactionFilter(date_from=date(2026, 1, 1), date_to=date(2026, 1, 31), account_id=account.id)
TransactionFilter(category_id=category.id, merchant="Tesco", min_amount="10", max_amount="50")
TransactionFilter(direction="out", uncategorised=True, no_merchant=True)
```

`category_id` includes its subcategories, and `merchant` is the whole name, in any case.
`min_amount` and `max_amount` are sizes, so they match money in and out alike. `direction` is `"in"`
or `"out"` and, like the totals, leaves out transfers between your own accounts. `uncategorised` and
`no_merchant` find transactions that still need those details.

## Searching

```python
session.transactions.list(TransactionFilter(search="groceries jan 2026"))
```

Every word of `search` must match, each in any of the description, merchant, note, category,
subcategory, currency, account name, bank, account type, profile name, merchant type, amount or
date.

`list` also takes `page`, `page_size` (at most 500), `sort`, `descending` and, for the family admin,
`everyone=True` to include every profile's accounts.

## Total cards (Pro)

```python
choice = session.total_currencies()  # available, currencies, hidden
session.set_hidden_total_currencies(["USD"])  # [] shows them all again
```

This is the signed-in profile's choice of which currencies the app shows total cards for on
Transactions. It does not change `page.totals`. The admin's `currencies` are every profile's.
Without Pro, `available` is false and setting raises `TransactionLimitError`.
