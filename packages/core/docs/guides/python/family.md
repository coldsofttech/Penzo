# Families and sign-in

A **family** holds your data in its own encrypted database. You sign in to it as one of its
[profiles](profile.md) and get a **session**.

The guides follow on from each other, so run their examples in this order: this page,
[profiles](profile.md), then [accounts](accounts/README.md). They save to your user data folder; to try
them elsewhere, [choose the data folder](../python.md#client).

- [Create a family](#create-a-family)
- [Sign in as the admin](#sign-in-as-the-admin)
- [Passwords](#passwords)
- [Recovery](#recovery)
- [Manage families](#manage-families)
- [Errors](#errors)

## Create a family

Creating a family also creates its first profile, the **admin**. The family password is the
admin's password.

```python
from datetime import date

import penzo
from penzo.profiles import Avatar

with penzo.client() as client:
    created = client.family.create(
        "Smith",
        "correct-horse-battery",  # the family password, 12 to 60 characters
        "Asha",  # the admin's name
        date(1988, 3, 14),  # the admin's date of birth
        avatar=Avatar.BIRD,
    )
    recovery_key = created.recovery_key
    print(created.family.name)  # Smith
    print(recovery_key)  # show this once; it cannot be read again
```

> **Keep the recovery key somewhere safe.** Without both the family password and the recovery key,
> nobody can read the data, and there is no other way to get it back.

`create` returns a `NewFamily`, with the `family` and its `recovery_key`.

## Sign in as the admin

`login` returns a `FamilySession`. Use it in a `with` block so it is logged out when you finish. The
family name is not case sensitive.

```python
with penzo.client() as client:
    with client.family.login("smith", "correct-horse-battery") as session:
        print(session.family.name)  # Smith
        print(session.is_admin)  # True
        print([p.name for p in session.profiles.list()])  # ['Asha']
```

`session.logout()` does the same as leaving the block. Closing the client logs out every open session.
`session.logged_out` tells you whether that has happened.

Before showing something only the admin can do, call `session.require_admin()`. It raises
`NotAllowedError` for anyone else.

## Passwords

A password is 12 to 60 characters.

| Situation | What to do |
| --- | --- |
| You know your password and want a new one | `session.change_password(current, new)` |
| A member forgot theirs | The admin calls `session.profiles.reset_password(profile_id)` |
| The admin forgot the family password | [Use the recovery key](#recovery) |

```python
with penzo.client() as client:
    with client.family.login("Smith", "correct-horse-battery") as session:
        session.change_password("correct-horse-battery", "blue-kettle-morning")
```

Changing a password does not re-encrypt your data, and the recovery key stays the same.

### Wrong attempts

From the fifth wrong attempt, sign-in is locked for 30 seconds. Each further wrong attempt doubles
the wait, up to 15 minutes. The count is saved, so restarting the app does not clear it. A correct
password resets it.

## Recovery

The recovery key sets a new family password when the admin has forgotten it. It can be typed with
or without dashes and spaces, in any case.

```python
with penzo.client() as client:
    print(client.family.check_recovery_key("Smith", recovery_key))  # True; changes nothing
    client.family.recover("Smith", recovery_key, "green-lantern-evening")

    with client.family.login("Smith", "green-lantern-evening") as session:
        # The old key still works until you replace it.
        recovery_key = session.new_recovery_key("green-lantern-evening")
        print(recovery_key)  # show this once; the old key no longer works
```

Only the admin can create a new recovery key. Do this if the old one may have been seen or lost.

## Manage families

```python
with penzo.client() as client:
    for family in client.family.list():  # oldest first
        print(family.name, family.is_primary, client.family.is_read_only(family.id))

    print(client.family.can_create())  # False: Free allows one family

    family = client.family.list()[0]
    client.family.set_primary(family.id)
    print(client.family.get(family.id).name)  # Smith
```

Free allows one family on a computer; an add-on can allow more. If the limit later drops, nothing is
deleted: the primary family, then the oldest, stay writable.

## Errors

Family errors are subclasses of `FamilyError`, which is a `ValueError`.

```python
from datetime import date

from penzo.family import FamilyLimitError, InvalidCredentialsError, TooManyAttemptsError

with penzo.client() as client:
    try:
        client.family.create("Jones", "another-long-password", "Sam", date(1985, 1, 1))
    except FamilyLimitError as error:
        print(error)

    try:
        client.family.login("Smith", "not-the-password")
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

Profiles and accounts have their own errors: see [profile errors](profile.md#errors) and
[account errors](accounts/limits.md#errors).
