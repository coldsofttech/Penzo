# Archive and remove profiles

Part of the [profile guide](README.md).

## Archive and bring back

Archive a profile for someone who has moved out. It stops using a slot.

```python
from datetime import date

import penzo

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.archive(mia.id)
        print(len(profiles.list()), len(profiles.list(include_archived=True)))  # 2 3
        profiles.unarchive(mia.id)  # needs a free slot
```

## Remove a profile

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.remove(mia.id)  # her name can be used again
        print([p.name for p in profiles.list()])  # ['Asha', 'Ravi']
```

A profile with accounts can only be removed once you say what to do with them: see
[remove a profile that has accounts](../accounts/profiles.md#remove-a-profile-that-has-accounts).

## Juniors who turn 18

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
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
    with client.families.login("Smith", "green-lantern-evening") as session:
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
