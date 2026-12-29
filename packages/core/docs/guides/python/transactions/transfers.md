# Transfers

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

`can_suggest_transfers()` says whether the plan suggests transfers, and `transfer_days()` returns the
setting above. Each `TransferSuggestion` has
`out_id`, `in_id`, `date`, `in_date`, both account names and descriptions, `amount_minor`,
`currency`, `card_payment` and `to_family`.

## Several currencies and one view (Pro)

An account can hold currencies besides its main one. Each transaction is in one of them.

```python
session.accounts.set_currencies(account.id, [{"currency": "INR"}])
session.transactions.add(account.id, day, 50_000, currency="INR")
# Exchange inside the account: name it as its own transfer account.
session.transactions.add(
    account.id,
    day,
    -10_000,
    transfer_account_id=account.id,
    transfer_currency="INR",
    transfer_rate="105",
)
session.accounts.get(account.id).other_currencies  # each with its own balance
```

Exchange rates and converted totals are actions of the Currency add-on, run with
`client.run_addon_action(name, session, arguments)`: `currency.pair_save` (admin),
`currency.convert` and `currency.totals`. `session.transactions.daily_totals()` gives money in and
out by day and currency.
