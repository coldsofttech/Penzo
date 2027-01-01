# Archive and delete profiles

Part of the [profile guide](README.md).

## Archive and bring back

Archiving is the first step of deleting a profile. Nothing is erased, it stops using a slot and it
cannot sign in. The admin can archive any other profile, and an adult their own,
which needs their password: `profiles.archive(profile_id, password)`.

```python
from datetime import date

import penzo

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.archive(mia.id)
        print(len(profiles.list()), len(profiles.list(include_archived=True)))  # 2 3
        mia, temporary = profiles.unarchive(mia.id)  # needs a free slot
        print(temporary)  # show once; Mia chooses her own password when she next signs in
```

Restoring replaces the old password with a temporary one. The password is `None` if the profile was
not archived.

## Delete a profile permanently

Only the admin can, and only once it is archived. Its details are erased and this cannot be undone.

```python
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        profiles = session.profiles
        mia = next(p for p in profiles.list() if p.name == "Mia Rose")

        profiles.archive(mia.id)
        profiles.remove(mia.id)  # erases her; the name can be used again
        print([p.name for p in profiles.list()])  # ['Asha', 'Ravi']
```

A profile with accounts can only be deleted once you say what to do with them: see
[remove a profile that has accounts](../accounts/profiles.md#remove-a-profile-that-has-accounts).

## Delete the family

`session.delete_family(password)` erases the family, its data and kept statements. It needs the admin
and the family password, and raises `FamilyHasProfilesError` while another profile exists, active or
archived. `session.profiles_blocking_deletion()` names them. Offer `penzo.exports.full_export` first;
`penzo.exports.profile_export` covers the signed-in profile alone.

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
| `ProfileNotFoundError` | there is no such profile |
| `DuplicateProfileError`, `ProfileLimitError` | the name is taken, or there is no free slot |
| `ProfileHasAccountsError` | a profile with accounts is deleted without saying what to do with them |
| `ReadOnlyProfileError` | a profile beyond the plan limit is changed |
