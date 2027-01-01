# Profiles

A **profile** is a person in a [family](../family/README.md). The first one is the **admin**, made when the
family is created. Each profile is an `adult` (18 or over) or a `junior` (under 18).

These examples follow on from the [family guide](../family/README.md), so the family is `Smith` and its
password is `green-lantern-evening`.

## Pages

| Page | What it covers |
| --- | --- |
| [Member sign-in and changes](members.md) | Sign in as a member, Change a profile |
| [Archive and delete profiles](removing.md) | Archive and bring back, Delete a profile permanently, Delete the family, Juniors who turn 18, Errors |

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
    with client.families.login("Smith", "green-lantern-evening") as session:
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
`client.families.avatars()` lists every avatar installed, `client.families.premium_avatars()` those the
add-ons add, and `client.families.locked_avatars()` those that cannot be chosen.

| Group | Values |
| --- | --- |
| Animals | `bug`, `bird`, `piggy_bank` |
| Vehicles | `car` |
| Nature | `tree`, `sun`, `moon` |
| Hobbies | `music`, `book` |
| Favourites | `star` |

Next: [Member sign-in and changes](members.md)
