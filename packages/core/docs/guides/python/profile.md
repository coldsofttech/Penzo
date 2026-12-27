# Profiles

A **profile** is a person in a [family](family.md). The first one is the **admin**, made when the
family is created. Each profile is an `adult` (18 or over) or a `junior` (under 18).

These examples follow on from the [family guide](family.md), so the family is `Smith` and its
password is `green-lantern-evening`.

- [Profile types and tax regions](#profile-types-and-tax-regions)
- [Add profiles](#add-profiles)
- [Sign in as a member](#sign-in-as-a-member)
- [Change a profile](#change-a-profile)
- [Archive and bring back](#archive-and-bring-back)
- [Remove a profile](#remove-a-profile)
- [Juniors who turn 18](#juniors-who-turn-18)
- [Errors](#errors)

## Profile types and tax regions

`ProfileType` and `TaxRegion` are imported from `penzo.profiles`. Pass a member or its value.

| Member | Value | Meaning |
| --- | --- | --- |
| `ProfileType.ADULT` | `"adult"` | 18 or over |
| `ProfileType.JUNIOR` | `"junior"` | Under 18 |
| `TaxRegion.UK` | `"UK"` | Pays tax in the UK |
| `TaxRegion.INDIA` | `"IN"` | Pays tax in India |
| `TaxRegion.US` | `"US"` | Pays tax in the US |

Each region has a `.code`, a `.full_name` and a `.country`: `TaxRegion.UK.country` is `Country.GB`.

## Add profiles

Only the admin can add profiles, and each needs a date of birth.

```python
from datetime import date

import penzo
from penzo.profiles import Avatar, ProfileType, TaxRegion

with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        profiles.create(
            "Ravi", ProfileType.ADULT, date_of_birth=date(1990, 7, 2), avatar=Avatar.MOON
        )
        profiles.create(
            "Mia", ProfileType.JUNIOR, date_of_birth=date(2018, 5, 17), tax_region=TaxRegion.INDIA
        )

        for profile in profiles.list():  # oldest first
            print(profile.name, profile.type, profile.tax_region)
```

- If you leave out the tax region, the family's region is used (`session.tax_region`, changed with
  `session.set_tax_region(TaxRegion.INDIA)`).
- An [avatar](#avatars) is a `penzo.profiles.Avatar`. If you leave it out, it is `Avatar.STAR`.
- Free allows 2 adults, including the admin, and 1 junior. `profiles.has_free_slot(ProfileType.JUNIOR)` tells
  you before you try.

### Avatars

Pass the enum member, such as `Avatar.MOON`, or its value, such as `"moon"`. `.code` gives the value and `.full_name`
the name to show, such as `Piggy bank`. `list(Avatar)` gives
the free ones. With the Pro families add-on, `from penzo_addon_families import ProAvatar` gives the Pro ones, such
as `ProAvatar.ROCKET`.
`client.family.avatars()` lists every avatar installed, `client.family.premium_avatars()` those the
add-ons add, and `client.family.locked_avatars()` those that cannot be chosen.

| Group | Values |
| --- | --- |
| Animals | `bug`, `bird`, `piggy_bank` |
| Vehicles | `car` |
| Nature | `tree`, `sun`, `moon` |
| Hobbies | `music`, `book` |
| Favourites | `star` |

## Sign in as a member

A new member has no password yet. The admin gives them a temporary one, which the member must
replace the first time they sign in.

```python
# 1. The admin creates a temporary password and hands it to Ravi.
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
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

Until the temporary password is replaced, anything else raises `PasswordChangeRequiredError`. If a
member forgets their password, the admin calls `reset_password` again.

`sign_ins` returns a `SignInProfile` for each profile, with its `id`, `name`, `avatar` and `is_admin`, with the admin first. Use it
to build a "who is signing in?" screen.

A member can change only their own name, avatar and password; an adult can also change their own tax
region and date of birth. Anything reserved for the admin raises
`NotAllowedError`.

> Profiles control what people can **do**, but are **not a security boundary**: all of a family's
> data is encrypted with one key, which every member's sign-in opens.

## Change a profile

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia")

        profiles.rename(mia.id, "Mia Rose")
        profiles.update(
            mia.id, avatar=Avatar.TREE, tax_region=TaxRegion.UK
        )  # several changes at once
        profiles.set_avatar(mia.id, Avatar.MUSIC)  # or change only the avatar
        profiles.set_date_of_birth(mia.id, date(2018, 5, 18))
        print(profiles.get(mia.id).age_on(date(2030, 4, 6)))  # 11
```

`update` saves all of its changes or none of them. `set_tax_region` changes only the tax region.

## Archive and bring back

Archive a profile for someone who has moved out. It stops using a slot.

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.archive(mia.id)
        print(len(profiles.list()), len(profiles.list(include_archived=True)))  # 2 3
        profiles.unarchive(mia.id)  # needs a free slot
```

## Remove a profile

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.remove(mia.id)  # her name can be used again
        print([p.name for p in profiles.list()])  # ['Asha', 'Ravi']
```

A profile with accounts can only be removed once you say what to do with them: see
[remove a profile that has accounts](accounts/profiles.md#remove-a-profile-that-has-accounts).

## Juniors who turn 18

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        for junior in profiles.due_for_adulthood():  # today, or pass a date
            profiles.convert_to_adult(junior.id)
            print(junior.name, profiles.is_read_only(junior.id))
```

Conversion always succeeds. With no free adult slot the profile becomes read-only until one frees
up. Nothing is deleted.

## Errors

Profile errors are subclasses of `ProfileError`, which is a `ValueError`.

```python
from penzo.profiles import DuplicateProfileError, ProfileLimitError, ProfileType

with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        try:
            session.profiles.create("Kim", ProfileType.ADULT, date_of_birth=date(1995, 1, 1))
        except ProfileLimitError as error:
            print(error)  # Free already has its 2 adults

        try:
            session.profiles.create("Ravi", ProfileType.JUNIOR, date_of_birth=date(2020, 1, 1))
        except DuplicateProfileError as error:
            print(error)
```

| Error | Raised when |
| --- | --- |
| `ProfileError` | a detail is not allowed |
| `ProfileNotFoundError` | there is no such profile, or it was removed |
| `DuplicateProfileError`, `ProfileLimitError` | the name is taken, or there is no free slot |
| `ProfileHasAccountsError` | a profile with accounts is removed without saying what to do with them |
| `ReadOnlyProfileError` | a profile beyond the plan limit is changed |
