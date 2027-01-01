# Manage accounts

Change, close or delete an account of the signed-in profile.

## Change an account

Details you leave out stay as they are.

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        accounts = session.accounts
        everyday = next(a for a in accounts.list() if a.name == "Everyday")

        accounts.update(everyday.id, name="Bills", institution=Institution.MONZO)
        print(accounts.get(everyday.id).name)  # Bills
```

The currency of an account that has transactions cannot be changed.

To set an opening balance and read the current one, see
[Transactions](../transactions/README.md#opening-balance).

## Close and reopen

Closing keeps the history and frees the slot.

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        accounts = session.accounts
        wallet = next(a for a in accounts.list() if a.name == "Wallet")

        accounts.close(wallet.id)
        print([a.name for a in accounts.list()])  # ['Bills', 'Rainy day']
        print(len(accounts.list(include_closed=True)))  # 3
        accounts.reopen(wallet.id)  # needs a free slot
```

## Delete an account

Deleting also removes the account's statements and transactions. Show what would go, and ask for
confirmation first.

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        accounts = session.accounts
        wallet = next(a for a in accounts.list() if a.name == "Wallet")

        contents = accounts.contents(wallet.id)
        print(contents.statements, contents.transactions)  # 0 0
        accounts.delete(wallet.id)
```

`contents` returns an `AccountContents`, the number of `statements` and `transactions` the account
holds.

Next: [Accounts and profiles](profiles.md)
