# Your own institutions

Part of the [institution guide](README.md).

## Add your own institutions

The family's admin can add institutions that are missing from the list. A name and kind are required,
and a country (`Country`, such as `Country.GB`) is optional. `session.institutions.list()` returns shipped and custom ones
together.

What the admin adds is theirs alone, with `shared` as `False`, until they approve it for the family.
It then appears in `pending()` and in their notifications, like a name typed on an account.

```python
import penzo
from penzo.countries import Country
from penzo.institutions import Institution, InstitutionKind

with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        institutions = session.institutions
        union = institutions.create(
            "My Credit Union", InstitutionKind.BUILDING_SOCIETY, country=Country.US
        )
        institutions.update(union.id, name="Our Credit Union")  # accounts using it follow

        institutions.delete(union.id)
        print([p.name for p in institutions.list() if p.custom])  # []
```

| Change | What happens to accounts |
| --- | --- |
| Rename | Every profile's accounts at it, and [saved statement formats](../statements.md#saved-formats) for it, take the new name. |
| Delete | They keep the name as typed text. |

A name must differ from every shipped and custom institution, ignoring case.

## Review what waits for approval

An account accepts any institution name. The admin can review the ones that are not listed, along with
the institutions they added and have not approved. Each has its name, the countries of the accounts using it and the profiles' names.

```python
# Inside the `with` block of the example above.
for waiting in institutions.pending():
    print(waiting.name, waiting.countries, waiting.profiles)

institutions.approve("pen", "Pen Bank", "bank", country="GB")  # add it; accounts follow
institutions.merge("Monso", "Monzo")  # use a listed one on every account
institutions.dismiss("Jar")  # keep it as typed text and stop offering it
```

## Errors

Institution errors are subclasses of `InstitutionError`, which is a `ValueError`. All are imported
from `penzo.institutions`.

| Error | Raised when |
| --- | --- |
| `InstitutionError` | a name, kind or country is not allowed, or a change is not possible |
| `DuplicateInstitutionError` | an institution with this name already exists |
| `InstitutionNotFoundError` | the family has no such custom institution |

`family.institutions.custom_limit()` returns how many institutions of its own the plan allows.
`None` means there is no limit.

Known institutions are returned as `InstitutionInfo`, and names waiting for approval as
`PendingInstitution`. Adding more than the plan allows raises `InstitutionLimitError`.

## Pro institutions

With the Pro institutions add-on, `ProInstitution` has a member for each bank and company it adds.
Use one where you would use `Institution` or the name.

```python
from penzo_addon_institutions import ProInstitution

ProInstitution.HALIFAX  # "Halifax"
```
