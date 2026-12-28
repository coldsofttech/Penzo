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

## Changing

```python
session.transactions.update(transaction.id, category_id=category.id, note="Birthday")
session.transactions.delete(transaction.id)  # added by hand only
session.transactions.set_category([first.id, second.id], category.id)  # Pro
```

An imported transaction's date and amount are locked: changing one raises `LockedValueError`.
Its description can be overridden. `original_description` then holds the statement's wording,
which search still matches and re-imports are checked against; set `description` back to it to
restore it. A category and merchant left out of `add` are filled in from the description,
as they are on import. Removing a category moves its transactions to **Other**.

## Transfers

```python
sent = session.transactions.add(current.id, date(2026, 1, 2), -1000, transfer_account_id=savings.id)
session.transactions.update(sent.id, amount_minor=-2500)  # both sides change
session.transactions.update(sent.id, transfer_account_id=None)  # unlinks
```

Naming your other account adds the opposite entry there and links the two by `transfer_id`. The
category is Transfers, "Between my accounts" unless you give another Transfers one. When the
currencies differ, pass `transfer_amount_minor`, the size in the other account's currency.
Removing the link, changing to a category outside Transfers, or deleting one side also removes the
other, or only unlinks it if it was imported. A bulk category change unlinks and keeps both.

Linked transfers and "Between my accounts" are counted, but are not money in or out.

### Between family members

```python
session.set_family_transfers(True)  # admin only, off by default
target = session.accounts.transfer_targets()[0]  # names and owners, no balances
session.transactions.add(account.id, date(2026, 1, 2), -1000, transfer_account_id=target.id)
```

The category is Transfers, "Between family accounts". The other side has `transfer_received` set:
its owner can change only its note and category. Each profile counts its side as money out or in,
and listing with `everyone=True` leaves both out.

## Opening balance

```python
session.accounts.update(account.id, opening_balance_minor=50_000, opening_date=date(2026, 1, 31))
session.accounts.get(account.id).balance_minor  # plus everything dated after 31 January
```

With no opening balance, `balance_minor` is `None`, and `net_minor` and `net_date` give what the
transactions add up to. Both are `None` when there are none.

What a credit card owes is negative. Give both values or neither; pass `None` for both to clear.
