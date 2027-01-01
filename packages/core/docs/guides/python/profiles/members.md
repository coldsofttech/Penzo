# Member sign-in and changes

Part of the [profile guide](README.md).

## Sign in as a member

A new member has no password yet. The admin gives them a temporary one, which the member must
replace the first time they sign in.

```python
from datetime import date

import penzo
from penzo.profiles import Avatar, ProfileType, TaxRegion

# 1. The admin creates a temporary password and hands it to Ravi.
with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        ravi = next(p for p in session.profiles.list() if p.name == "Ravi")
        temporary = session.profiles.reset_password(ravi.id)
        print(temporary)  # shown once

# 2. Ravi chooses their profile and signs in.
with penzo.client() as client:
    family = client.families.list()[0]
    choices = client.families.sign_ins(family.id)  # readable before anyone signs in
    ravi = next(c for c in choices if c.name == "Ravi")

    with client.families.login(family.name, temporary, ravi.id) as session:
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
    with client.families.login("Smith", "green-lantern-evening") as session:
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

Next: [Archive and delete profiles](removing.md)
