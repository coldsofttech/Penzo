# Use an institution

Part of the [institution guide](README.md).

## Use an institution

Each member's value is the institution's name, which is what an account stores.

```python
from penzo.institutions import Institution, InstitutionKind

print(Institution.BANK_OF_AMERICA)  # Bank of America
print(Institution("Monzo").name)  # MONZO
```

Pass a member wherever an account takes an institution. This example follows on from the
[account guide](../accounts/README.md), which adds the accounts:

```python
import penzo

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.list()[0]
        print(
            session.accounts.update(account.id, institution=Institution.CAPITAL_ONE).institution
        )  # Capital One
```

## Use any other institution

Type its name. Names that aren't in the list are stored as they are.

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.list()[0]
        updated = session.accounts.update(account.id, institution="My Credit Union")
        print(updated.institution)  # My Credit Union
```

An institution name can be up to 60 characters. Leave it out for accounts that have none, such as cash.

Next: [Your own institutions](own.md)
