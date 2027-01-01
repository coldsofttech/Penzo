# Limits and errors

What the Free plan allows, and what Penzo raises when something is not allowed.

## Types and limits

Free limits the **open** accounts of each profile:

| Types | Adult | Junior |
| --- | --- | --- |
| `current` | 1 | 0 |
| `savings`, `cash`, `wallet`, `other` (shared) | 2 | 1 |
| `credit` (credit card or finance) | 1 | 0 |

An add-on can raise these. Check for room before you offer to add one:

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        print(session.accounts.has_free_slot(AccountType.CREDIT))  # True
        print(session.accounts.has_free_slot(AccountType.WALLET))  # False: no shared slot left
```

## Errors

Account errors are subclasses of `AccountError`, which is a `ValueError`.

```python
from penzo.accounts import AccountError, AccountLimitError
from penzo.countries import Country

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        try:
            session.accounts.create(
                "Holiday",
                AccountType.CURRENT,
                Currency.EUR,
                institution="Monzo",
                country=Country.GB,
            )
        except AccountLimitError as error:
            print(error)

        try:
            session.accounts.create("Coins", AccountType.CASH, "XYZ")
        except AccountError as error:
            print(error)
```

| Error | Raised when |
| --- | --- |
| `AccountError` | a detail is not allowed, or a change is not possible |
| `AccountNotFoundError` | the signed-in profile has no such account |
| `AccountLimitError` | the plan allows no more accounts of this type |
| `ReadOnlyAccountError` | an account beyond the plan limit, or of a read-only profile, is changed |

Next: [Manage accounts](managing.md)
