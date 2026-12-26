# Families, profiles and sign-in

A **family** holds your data in its own encrypted database. A **profile** is a person in that
family. You sign in to a family as one of its profiles and get a **session**.

The examples below follow on from each other, so run them in order. They save to your user data
folder; to try them elsewhere, [choose the data folder](../python.md#client).

- [Create a family](#create-a-family)
- [Sign in as the admin](#sign-in-as-the-admin)
- [Add profiles](#add-profiles)
- [Sign in as a member](#sign-in-as-a-member)
- [Passwords](#passwords)
- [Recovery](#recovery)
- [Manage profiles](#manage-profiles)
- [Manage families](#manage-families)
- [Errors](#errors)

## Create a family

Creating a family also creates its first profile, the **admin**. The family password is the
admin's password.

```python
from datetime import date

import penzo
from penzo.family.profiles import Avatar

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

## Sign in as the admin

`login` returns a session. Use it in a `with` block so it is logged out when you finish. The
family name is not case sensitive.

```python
with penzo.client() as client:
    with client.family.login("smith", "correct-horse-battery") as session:
        print(session.family.name)  # Smith
        print(session.is_admin)  # True
        print([p.name for p in session.profiles.list()])  # ['Asha']
```

`session.logout()` does the same as leaving the block. Closing the client logs out every open session.

## Add profiles

Only the admin can add profiles. A profile is an `adult` (18 or over) or a `junior` (under 18), and
needs a date of birth.

```python
with penzo.client() as client:
    with client.family.login("Smith", "correct-horse-battery") as session:
        profiles = session.profiles
        ravi = profiles.create(
            "Ravi", "adult", date_of_birth=date(1990, 7, 2), avatar=Avatar.ROCKET
        )
        mia = profiles.create("Mia", "junior", date_of_birth=date(2018, 5, 17), tax_region="IN")

        for profile in profiles.list():
            print(profile.name, profile.type, profile.tax_region)
```

- A tax region is `UK`, `IN` or `US`. If you leave it out, the family's region is used
  (`session.tax_region`, changed with `session.set_tax_region("IN")`).
- An [avatar](#avatars) is a `penzo.family.profiles.Avatar`. If you leave it out, it is `Avatar.STAR`.
- Free allows 2 adults, including the admin, and 1 junior.

### Avatars

Pass the enum member, such as `Avatar.MOON`, or its value, such as `"moon"`. `list(Avatar)` gives
them all.

| Group | Values |
| --- | --- |
| Animals | `bug`, `bird`, `piggy_bank` |
| Vehicles | `car`, `bicycle`, `scooter`, `train`, `airplane`, `rocket` |
| Nature | `tree`, `flower`, `sun`, `moon`, `snowflake` |
| Hobbies | `controller`, `music`, `palette`, `book`, `trophy` |
| Favourites | `star` |

## Sign in as a member

A new member has no password yet. The admin gives them a temporary one, which the member must
replace the first time they sign in.

```python
# 1. The admin creates a temporary password and hands it to Ravi.
with penzo.client() as client:
    with client.family.login("Smith", "correct-horse-battery") as session:
        ravi = next(p for p in session.profiles.list() if p.name == "Ravi")
        temporary = session.profiles.reset_password(ravi.id)
        print(temporary)  # shown once

# 2. Ravi chooses their profile and signs in.
with penzo.client() as client:
    family = client.family.list()[0]
    choices = client.family.sign_ins(family.id)  # readable before anyone signs in
    ravi = next(c for c in choices if c.name == "Ravi")

    with client.family.login(family.name, temporary, ravi.id) as session:
        print(session.must_change_password)  # True
        session.change_password(temporary, "ravis-own-password")
        print(session.must_change_password)  # False
        print(session.is_admin)  # False
```

Until the temporary password is replaced, anything else raises `PasswordChangeRequiredError`.

`sign_ins` returns each profile's `id`, `name`, `avatar` and `is_admin`, with the admin first. Use it
to build a "who is signing in?" screen.

A member can change only their own name, avatar and password. Anything reserved for the admin raises
`NotAllowedError`.

> Profiles control what people can **do**, but are **not a security boundary**: all of a family's
> data is encrypted with one key, which every member's sign-in opens.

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

## Manage profiles

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia")

        profiles.rename(mia.id, "Mia Rose")
        profiles.update(mia.id, avatar=Avatar.BICYCLE, tax_region="UK")  # several changes at once
        profiles.set_avatar(mia.id, Avatar.MUSIC)  # or change only the avatar
        print(profiles.get(mia.id).age_on(date(2030, 4, 6)))  # 11

        profiles.archive(mia.id)  # frees her slot
        print(len(profiles.list()), len(profiles.list(include_archived=True)))  # 2 3
        profiles.unarchive(mia.id)
```

| Method | What it does |
| --- | --- |
| `set_avatar`, `set_tax_region`, `set_date_of_birth` | Change one detail. |
| `remove(profile_id)` | Removes a profile. Its name can be used again. |
| `due_for_adulthood(on=None)` | Juniors who are 18 or over, so you can offer to convert them. |
| `convert_to_adult(profile_id)` | Makes such a junior an adult. |
| `is_read_only(profile_id)` | Whether the plan stops changes to the profile. |

A junior converted when there is no free adult slot becomes read-only until one frees up. Nothing is
deleted.

## Manage families

```python
with penzo.client() as client:
    for family in client.family.list():  # oldest first
        print(family.name, family.is_primary, client.family.is_read_only(family.id))

    family = client.family.list()[0]
    client.family.set_primary(family.id)
    print(client.family.get(family.id).name)  # Smith
```

Free allows one family on a computer; an add-on can allow more. If the limit later drops, nothing is
deleted: the primary family, then the oldest, stay writable.

## Errors

Family errors are subclasses of `FamilyError`, and profile errors of `ProfileError`. Both are
`ValueError`s.

```python
from penzo.family import FamilyLimitError, InvalidCredentialsError, TooManyAttemptsError
from penzo.family.profiles import ProfileLimitError

with penzo.client() as client:
    try:
        client.family.create("Jones", "another-long-password", "Sam", date(1985, 1, 1))
    except FamilyLimitError as error:
        print(error)

    with client.family.login("Smith", "green-lantern-evening") as session:
        try:
            session.profiles.create("Leo", "junior", date_of_birth=date(2020, 1, 1))
        except ProfileLimitError as error:
            print(error)

    try:
        for _ in range(10):
            try:
                client.family.login("Smith", "not-the-password")
            except InvalidCredentialsError as error:
                print(error)  # Wrong family name or password.
    except TooManyAttemptsError as error:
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
| `ProfileError`, `ProfileNotFoundError` | a detail is not allowed, or there is no such profile |
| `DuplicateProfileError`, `ProfileLimitError` | the name is taken, or there is no free slot |
| `ReadOnlyProfileError` | a profile beyond the plan limit is changed |
