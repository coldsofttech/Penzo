# Manage families

Part of the [family guide](README.md).

## Manage families

```python
import penzo

with penzo.client() as client:
    for family in client.families.list():  # oldest first
        print(family.name, family.is_primary, client.families.is_read_only(family.id))

    print(client.families.can_create())  # False: Free allows one family

    family = client.families.list()[0]
    client.families.set_primary(family.id)
    print(client.families.get(family.id).name)  # Smith
```

Free allows one family on a computer; an add-on can allow more. If the limit later drops, nothing is
deleted: the primary family, then the oldest, stay writable.

## Main currency

```python
session.main_currency  # the tax region's currency until chosen
session.set_main_currency("EUR")  # admin only
```

Accounts and transactions keep their own currencies; nothing is converted.

## Errors

Family errors are subclasses of `FamilyError`, which is a `ValueError`.

```python
from datetime import date

from penzo.families import FamilyLimitError, InvalidCredentialsError, TooManyAttemptsError

with penzo.client() as client:
    try:
        client.families.create("Jones", "another-long-password", "Sam", date(1985, 1, 1))
    except FamilyLimitError as error:
        print(error)

    try:
        client.families.login("Smith", "not-the-password")
    except InvalidCredentialsError as error:
        print(error)  # Wrong family name or password.
    except TooManyAttemptsError as error:  # after five wrong attempts
        print(f"Try again in {error.retry_after:.0f} seconds.")
```

| Error | Raised when |
| --- | --- |
| `FamilyError` | a name or password is not allowed, or the family is not found |
| `InvalidCredentialsError` | a name, password or recovery key is wrong |
| `TooManyAttemptsError` | sign-in is locked; `retry_after` gives the seconds |
| `DuplicateFamilyError`, `FamilyLimitError` | the name is taken, or the plan allows no more families |
| `NotAllowedError` | a member tries something only the admin can do |
| `PasswordChangeRequiredError` | a temporary password has not been replaced |
| `FamilyLoggedOutError` | a logged out session is used |
| `ReadOnlyFamilyError` | a read-only family is changed |

Profiles and accounts have their own errors: see [profile errors](../profiles/removing.md#errors) and
[account errors](../accounts/limits.md#errors).
