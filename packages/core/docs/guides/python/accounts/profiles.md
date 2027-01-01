# Accounts and profiles

Who can see an account, and what happens to accounts when a [profile](../profiles/README.md) is removed.

## Privacy

A profile sees only its own accounts. The admin can also read every profile's accounts with
`session.accounts.list(everyone=True)`; each account's `profile_id` says whose it is. Changing,
closing and deleting stay with the owner.

```python
with penzo.client() as client:
    ravi = next(
        c for c in client.families.sign_ins(client.families.list()[0].id) if c.name == "Ravi"
    )

    with client.families.login("Smith", "ravis-own-password", ravi.id) as session:
        session.accounts.create(
            "Ravi's current",
            AccountType.CURRENT,
            Currency.GBP,
            institution="Monzo",
            country=Country.GB,
        )
        print([a.name for a in session.accounts.list()])  # ["Ravi's current"]

    with client.families.login("Smith", "green-lantern-evening") as session:
        print(session.accounts.count_for(ravi.id))  # 1
        print([a.name for a in session.accounts.list(everyone=True)])  # ["Ravi's current"]
```

## Remove a profile that has accounts

Either move the accounts to another active profile with `transfer_accounts_to`, or remove them with
`delete_accounts=True`.

```python
from penzo.profiles import ProfileHasAccountsError

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        asha, ravi = profiles.list()

        try:
            profiles.archive(ravi.id)
            profiles.remove(ravi.id)
        except ProfileHasAccountsError as error:
            print(error)

        profiles.remove(ravi.id, transfer_accounts_to=asha.id)
        for account in session.accounts.list():
            print(account.name, account.read_only)  # Ravi's current is read-only
```

A transfer always succeeds, and the accounts keep their [account numbers](numbers.md). Any
account beyond the new owner's limit becomes read-only; it is still listed, and nothing is deleted.

Back to [Accounts](README.md)
