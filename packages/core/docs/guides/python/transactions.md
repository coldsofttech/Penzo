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

## Total cards (Pro)

```python
choice = session.total_currencies()  # available, currencies, hidden
session.set_hidden_total_currencies(["USD"])  # [] shows them all again
```

This is the signed-in profile's choice of which currencies the app shows total cards for on
Transactions. It does not change `page.totals`. The admin's `currencies` are every profile's.
Without Pro, `available` is false and setting raises `TransactionLimitError`.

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

## Transfers

```python
sent = session.transactions.add(current.id, date(2026, 1, 2), -1000, transfer_account_id=savings.id)
session.transactions.update(sent.id, amount_minor=-2500)  # both sides change
session.transactions.update(sent.id, transfer_account_id=None)  # unlinks
```

Naming your other account adds the opposite entry there and links the two by `transfer_id`. The
category is Transfers, "Between my accounts" unless you give another Transfers one. When the
currencies differ, pass `transfer_amount_minor`, the size in the other account's currency, or
`transfer_rate`, what one unit sent buys (a `Decimal` or text, not a float). `transfer_fee_minor`
is an optional fee in the sending account's currency. It is part of the amount sent, so sending
1,000.00 with a 5.00 fee converts 995.00. The transaction reports both as `transfer_rate` and
`transfer_fee_minor`.

The fee also has its own entry on the sending account, in Transfers / FX fee. The sending side
names it in `fee_id` and the entry names the sending side in `fee_of_id`. The entry only records
the fee: it is left out of balances and totals. Change the fee on the transfer. On the entry only
the note can be changed, and deleting it removes the fee.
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

### Suggested transfers (Pro)

```python
for found in session.transactions.transfer_suggestions():  # empty without the add-on
    session.transactions.confirm_transfer(found.out_id, found.in_id)  # or dismiss_transfer
session.transactions.set_transfer_days(5)  # 0 to 14, 3 to start, per profile
```

A suggestion pairs a payment with money received of the same size and currency in another of your
accounts, or another profile's while family transfers are on (it then shows only the account and
owner). Confirming keeps both entries: unlinking or deleting one never deletes the other. With the
add-on, "Card payments" is left out of money in and out even when unlinked. Links stay if it ends.

## Refunds (Pro)

```python
payments = session.transactions.refund_candidates(money_id)
# before the money is added:
session.transactions.refund_candidates_for(account_id, 3000, date(2025, 12, 4))
session.transactions.link_refund(money_id, payments[0].id)
session.transactions.refunds_of(payments[0].id)  # works on any plan
session.transactions.unlink_refund(money_id)  # works on any plan
```

A refund takes its payment's category and follows it. It is not money in: it reduces money out on
its own date. The refunds of a payment cannot add up to more than it. `refund_of_id` names the
payment, and the payment's `refunded_minor` how much has come back.

## Opening balance

```python
session.accounts.update(account.id, opening_balance_minor=50_000, opening_date=date(2026, 1, 31))
session.accounts.get(account.id).balance_minor  # plus everything dated after 31 January
```

With no opening balance, `balance_minor` is `None`, and `net_minor` and `net_date` give what the
transactions add up to. Both are `None` when there are none.

What a credit card owes is negative. Give both values or neither; pass `None` for both to clear.
