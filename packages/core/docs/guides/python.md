# Python guide

Everything an application needs is public in the `penzo` package, so you can build on it without
reaching into anything that starts with an underscore. Nothing here prints or exits; problems are
raised as exceptions.

```python
import penzo
from penzo import Money

price = Money.from_string("19.99", "GBP")

with penzo.client("penzo-data") as client:
    family = client.family.create("Smith", "a-long-password").family
    print(family.name, price.to_string())
```

## Where to import from

| Import from | What it holds |
| --- | --- |
| `penzo` | `client`, `Client`, `Money`, `MoneyError`, `__version__` |
| `penzo.money` | `Money`, `MoneyError`, `Direction`, `direction_of`, `inflow`, `outflow`, `to_account_sign` |
| `penzo.data` | ids, timestamps, statement dates, soft deletes and `DataError` |
| `penzo.family` | `Families`, `FamilySession`, `Family` and the family errors |
| `penzo.addons` | `Addon`, the contract a paid add-on follows |

## Installation

`penzo` needs Python 3.11 or newer. It is not published to PyPI yet. To use it from source:

```bash
cd packages/core
uv sync
```

## Money

`Money` is an exact amount: a whole number of minor units (pence, cents) and a three-letter,
upper-case currency code. It cannot be changed once made.

```python
from penzo import Money, MoneyError

price = Money.from_string("19.99", "GBP")
price.minor_units  # 1999
price.exponent  # 2 (digits after the point)
Money(500, "JPY").to_string()  # '500'

total = price + Money(1, "GBP")  # 2000 pence
refund = -price  # -1999 pence
price < total  # True

try:
    price + Money(1, "USD")
except MoneyError as error:
    print(error)  # currencies must match
```

- `from_string` takes plain digits, with an optional leading `-` and decimal point. It rejects
  spaces, separators, exponent notation and more decimal places than the currency allows.
- Amounts can be added, subtracted, negated and compared. Comparing different currencies with `<`
  or `>` raises `MoneyError`; `==` returns `False`.
- There is no multiplication or currency conversion.
- To add up a list, give `sum` a starting value: `sum(amounts, Money(0, "GBP"))`.
- `MoneyError.codes` lists the currency codes that were not accepted.

### Money in and out

Money out is negative and money in is positive, as seen from the account.

```python
from penzo.money import Money, direction_of, inflow, outflow, to_account_sign

amount = Money(2500, "GBP")
outflow(amount).minor_units  # -2500
inflow(amount).minor_units  # 2500
direction_of(outflow(amount))  # Direction.OUT
to_account_sign(amount, inverted=True).minor_units  # -2500
```

`outflow` and `inflow` take an amount that is zero or more. Use `inverted=True` for a statement that
shows spending as positive, such as a credit card.

## Ids, times and dates

```python
from penzo.data import new_id, parse_id, parse_statement_date, to_utc, utc_now

row_id = new_id()  # a new UUID string
parse_id(row_id.upper()) == row_id  # True: ids are returned in lower case
utc_now()  # timezone-aware, in UTC
parse_statement_date("2026-01-05")  # datetime.date(2026, 1, 5)
```

`to_utc` converts a timezone-aware `datetime` to UTC. A statement date is a plain date, so a
`datetime` is rejected. Invalid values raise `DataError`.

## Soft deletes

Records are marked as deleted instead of removed. The helpers work on any dataclass with a
`deleted_at` field, and return copies; saving them is up to you.

```python
from dataclasses import dataclass
from datetime import datetime

from penzo.data import active, delete_cascade, is_deleted, mark_deleted, restore, restore_cascade


@dataclass(frozen=True)
class Row:
    name: str
    deleted_at: datetime | None = None


batch, row = Row("batch"), Row("statement")

deleted = mark_deleted(row)
is_deleted(deleted)  # True
active([batch, deleted])  # [batch]; include_deleted=True keeps both
restore(deleted)  # same as row

gone, children = delete_cascade(batch, [row])  # one shared timestamp
back, children = restore_cascade(gone, children)
```

`restore_cascade` restores only the children deleted at the same time as the parent.

## Families

`penzo.client()` opens your data folder and brings it up to date. Without a path it uses your user
data folder (see [architecture](../architecture.md#the-data-folder)). Use it as a context manager,
or call `close()`, which also locks every unlocked family.

```python
import penzo

with penzo.client() as client:
    families = client.family
    created = families.create("Smith", "a-long-password")
    print(created.recovery_key)  # show this once; it cannot be read again

    with families.unlock("smith", "a-long-password") as session:
        session.family.name  # "Smith"
        session.change_password("a-long-password", "a-newer-password")

    families.recover("Smith", created.recovery_key, "a-third-password")
```

| Method | What it does |
| --- | --- |
| `create(name, password)` | Adds a family. Returns a `NewFamily` with `family` and `recovery_key`. |
| `unlock(name, password)` | Returns a `FamilySession`. |
| `recover(name, recovery_key, new_password)` | Sets a new password, and returns the family. |
| `check_recovery_key(name, recovery_key)` | Returns `True` when the key works. Changes nothing. |
| `get(family_id)` | Returns the family, or `None`. |
| `list()` | Returns all families, oldest first. |
| `set_primary(family_id)` | Makes this the primary family. |
| `is_read_only(family_id)` | Returns `True` when the plan does not allow changes to it. |

| `FamilySession` | What it does |
| --- | --- |
| `family`, `locked`, `read_only` | The family and the session's state. |
| `change_password(current_password, new_password)` | Changes the password. Data is not re-encrypted. |
| `new_recovery_key(password)` | Returns a new recovery key; the old one stops working. |
| `lock()` | Wipes the key and closes the family's data. Leaving a `with` block does this. |

A `Family` has `id`, `name`, `created_at`, `deleted_at` and `is_primary`.

- A name is 1 to 60 printable characters. Outer spaces are removed, and names are unique ignoring
  case.
- A password is 12 to 1024 characters.
- A recovery key is accepted with or without dashes and spaces, in any case.
- After five wrong attempts the family is locked for 30 seconds, doubling up to 15 minutes.
- Without both the password and the recovery key, the data cannot be read.

A session also has `profiles`, `tax_region` and `set_tax_region(region)`.

### Profiles

Profiles are an access convention, **not a security boundary**: everyone who knows the family
password can read all of its data.

```python
from datetime import date

with penzo.client() as client:
    with client.family.unlock("Smith", "a-long-password") as session:
        profiles = session.profiles
        asha = profiles.create("Asha", "adult")
        kid = profiles.create("Kid", "junior", date_of_birth=date(2018, 5, 17))
        kid.age_on(date(2030, 4, 6))  # 11
```

| Method | What it does |
| --- | --- |
| `create(name, profile_type, *, date_of_birth, tax_region, avatar)` | Adds a profile. |
| `get(id)`, `list(include_archived=False)` | Reads profiles. |
| `rename`, `set_avatar`, `set_tax_region`, `set_date_of_birth` | Change one detail. |
| `update(id, ...)` | Changes several details at once. |
| `archive(id)`, `unarchive(id)` | An archived profile does not count against the limit. |
| `remove(id)` | Removes a profile. |
| `due_for_adulthood(on=None)` | Juniors who are 18 or over, to offer conversion. |
| `convert_to_adult(id)` | Makes one an adult. |
| `is_read_only(id)` | Whether the plan stops changes to it. |

- A type is `adult` or `junior`. A junior needs a date of birth; an adult need not give one.
- A tax region is `UK`, `IN` or `US`, by default the family's. It is stored for later releases.
- An avatar is one of `penzo.profiles.AVATARS`.
- The date of birth is encrypted with the rest of the family's data and left out of `repr`.
- Free allows 2 adults and 1 junior. Profiles beyond the limit, such as a converted junior with no
  free adult slot, are read-only until a slot frees up. Nothing is deleted.

### Plan limit

Free allows one family on a computer. An add-on can allow more. If the limit later drops, nothing is
deleted: the primary family, then the oldest, stay writable. Core does not block changes to the
others, so check `is_read_only` first.

## Errors

| Error | Raised when |
| --- | --- |
| `MoneyError` | an amount, currency or money operation is invalid |
| `DataError` | an id, time, date or record is invalid |
| `FamilyError` | a name or password is invalid, or the family is not found |
| `InvalidCredentialsError` | a name, password or recovery key is wrong |
| `TooManyAttemptsError` | the family is locked out; `retry_after` gives the seconds |
| `FamilyLockedError` | a locked session is used |
| `DuplicateFamilyError` | a family with that name exists |
| `FamilyLimitError` | the plan allows no more families |
| `ReadOnlyFamilyError` | a read-only family is changed |
| `ProfileError` | a profile detail is invalid |
| `ProfileNotFoundError` | there is no such profile |
| `DuplicateProfileError` | the family has a profile with that name |
| `ProfileLimitError` | the plan allows no more profiles of that type |
| `ReadOnlyProfileError` | a profile beyond the limit is changed |

All of these are `ValueError`s, and every family error is a `FamilyError` and every profile error a
`ProfileError`. A problem with a database file itself can raise SQLAlchemy or
operating system errors, including `FileNotFoundError` when a family's data file is missing.

```python
import penzo
from penzo.family import DuplicateFamilyError, FamilyError

with penzo.client() as client:
    try:
        client.family.create("Smith", "short")
    except DuplicateFamilyError:
        print("That name is taken.")
    except FamilyError as error:
        print(error)  # Password is too short.
```

## Add-ons

A paid package registers a class under the `penzo.addons` entry-point group. Penzo creates it with a
host object and asks it for `family_limit()`: a positive
number, or `None` for no limit.

```python
class ProAddon:
    def __init__(self, host: object | None) -> None:
        self.host = host

    def family_limit(self) -> int | None:
        return 1 if self.host is None else 5
```

An add-on may also have `profile_limit(profile_type)`. A real add-on returns the Free limits when it
is not licensed.
