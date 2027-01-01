# Families and sign-in

A **family** holds your data in its own encrypted database. You sign in to it as one of its
[profiles](../profiles/README.md) and get a **session**.

The guides follow on from each other, so run their examples in this order: this page,
[profiles](../profiles/README.md), then [accounts](../accounts/README.md). They save to your user data folder; to try
them elsewhere, [choose the data folder](../../python.md#client).

## Pages

| Page | What it covers |
| --- | --- |
| [Passwords and recovery](passwords.md) | Passwords, Recovery |
| [Manage families](managing.md) | Manage families, Errors |
| [Home page figures](home.md) | First steps, plan usage and family settings |

## Create a family

Creating a family also creates its first profile, the **admin**. The family password is the
admin's password.

```python
from datetime import date

import penzo
from penzo.profiles import Avatar

with penzo.client() as client:
    created = client.families.create(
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
    with client.families.login("smith", "correct-horse-battery") as session:
        print(session.family.name)  # Smith
        print(session.is_admin)  # True
        print([p.name for p in session.profiles.list()])  # ['Asha']
```

`session.logout()` does the same as leaving the block. Closing the client logs out every open session.
`session.logged_out` tells you whether that has happened.

Before showing something only the admin can do, call `session.require_admin()`. It raises
`NotAllowedError` for anyone else.

Next: [Passwords and recovery](passwords.md)

## First steps and plan usage

A signed-in family says how far the profile has got and how much of the plan it uses.

```python
started = session.getting_started()
for step in started.steps:  # profiles (admin only), account, transaction, review
    print(step.key, step.done)

for usage in session.plan_usage():
    print(usage.key, usage.used, usage.limit)  # a limit of None is no limit
```

`review` is done once the profile has changed a transaction's merchant or category. When every
step is done, `finished` stays true and there are no steps.
