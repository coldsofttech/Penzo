# Institutions

An **institution** is whoever holds your money or lends it to you: a bank, a building society or a
company. `Institution`, imported from `penzo.institutions`, lists well known ones, so you
don't have to type their names. An [account](accounts/README.md)'s institution is free text, so any other name
works too.

- [Supported institutions](#supported-institutions)
- [Kind of institution](#kind-of-institution)
- [Use an institution](#use-an-institution)
- [Use any other institution](#use-any-other-institution)
- [Add your own institutions](#add-your-own-institutions)

## Supported institutions

| Region or use | Members |
| --- | --- |
| UK | `MONZO`, `HSBC`, `BARCLAYS`, `LLOYDS`, `NATWEST` |
| India | `HDFC`, `ICICI`, `SBI`, `AXIS`, `KOTAK` |
| US | `CHASE`, `BANK_OF_AMERICA`, `WELLS_FARGO`, `CITI` |
| UK and US | `CAPITAL_ONE` |

Pro adds more. They have no `Institution` member: `session.institutions.list()` returns them by name
when licensed.

An institution being listed does not mean Penzo can read its statements.

## Kind of institution

Every member has a `kind`, an `InstitutionKind`. Each kind has a `.code` and a `.full_name`, such as
`Building society`.

`Institution.CAPITAL_ONE.countries` is `(Country.GB, Country.US)`. An empty result means the institution is
offered everywhere.

Every `Institution` member is a bank. Pro and your own institutions can be any kind.

```python
from penzo.institutions import Institution, InstitutionKind

print(Institution.HSBC.kind.value)  # bank
print(Institution.MONZO.kind is InstitutionKind.BANK)  # True
```

The kind is a general label. A firm's status can differ by country and change over time, so don't use
it to decide whether money is protected. A name you type yourself has no kind.

## Use an institution

Each member's value is the institution's name, which is what an account stores.

```python
print(Institution.BANK_OF_AMERICA)  # Bank of America
print(Institution("Monzo").name)  # MONZO
```

Pass a member wherever an account takes an institution. This example follows on from the
[account guide](accounts/README.md), which adds the accounts:

```python
import penzo

with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.list()[0]
        print(
            session.accounts.update(account.id, institution=Institution.CAPITAL_ONE).institution
        )  # Capital One
```

## Use any other institution

Type its name. Names that aren't in the list are stored as they are.

```python
with penzo.client() as client:
    with client.family.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.list()[0]
        updated = session.accounts.update(account.id, institution="My Credit Union")
        print(updated.institution)  # My Credit Union
```

An institution name can be up to 60 characters. Leave it out for accounts that have none, such as cash.

## Add your own institutions

The family's admin can add institutions that are missing from the list. A name and kind are required,
and a country (`Country`, such as `Country.GB`) is optional. `session.institutions.list()` returns shipped and custom ones
together; everyone can list them.

```python
from penzo.countries import Country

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
| Rename | Every profile's accounts at it take the new name. |
| Delete | They keep the name as typed text. |

A name must differ from every shipped and custom institution, ignoring case.

## Review names typed on accounts

An account accepts any institution name. The admin can review the ones that are not listed. Each has
its name, the countries of the accounts using it and the profiles' names.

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
