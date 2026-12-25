# Python guide

Everything an application needs is public in the `penzo` package, so you can build on it without
reaching into anything that starts with an underscore. Nothing here prints or exits; problems are
raised as exceptions.

```python
import penzo
from penzo import Money

price = Money.from_string("19.99", "GBP")

with penzo.client("penzo.db") as client:
    family = client.family.create("Smith", "a-long-password")
    print(family.name, price.to_string())
```

## Where to import from

| Import from | What it holds |
| --- | --- |
| `penzo` | `client`, `Client`, `Money`, `MoneyError`, `__version__` |
| `penzo.money` | `Money`, `MoneyError`, `Direction`, `direction_of`, `inflow`, `outflow`, `to_account_sign` |
| `penzo.data` | ids, timestamps, statement dates, soft deletes and `DataError` |
| `penzo.family` | `Families`, `Family` and the family errors |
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

`penzo.client()` opens the database and brings it up to date. Without a path it uses your user data
folder (see [architecture](../architecture.md#the-database)); `":memory:"` keeps nothing on disk.
Use it as a context manager, or call `close()`.

```python
import penzo

with penzo.client(":memory:") as client:
    families = client.family
    smith = families.create("Smith", "a-long-password")

    families.verify("smith", "a-long-password")  # True
    families.get(smith.id)  # the Family, or None
    families.list()  # oldest first
    families.set_primary(smith.id)
    families.is_read_only(smith.id)  # False
```

| Method | What it does |
| --- | --- |
| `create(name, password)` | Adds a family and returns it. The first one is primary. |
| `get(family_id)` | Returns the family, or `None`. |
| `list()` | Returns all families, oldest first. |
| `verify(name, password)` | Returns `True` when both match. |
| `set_primary(family_id)` | Makes this the primary family. |
| `is_read_only(family_id)` | Returns `True` when the plan does not allow changes to it. |

A `Family` has `id`, `name`, `created_at`, `deleted_at` and `is_primary`.

- A name is 1 to 60 printable characters. Outer spaces are removed, and names are unique ignoring
  case.
- A password is 12 to 1024 characters.
- `verify` does not limit attempts, and the other methods do not ask for a password. Your
  application decides who may call them; see [security](../security.md).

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
| `DuplicateFamilyError` | a family with that name exists |
| `FamilyLimitError` | the plan allows no more families |

All of these are `ValueError`s, and the last two are also `FamilyError`s. `ReadOnlyFamilyError` is
defined but not raised yet. A problem with the database file itself can raise SQLAlchemy or
operating system errors.

```python
import penzo
from penzo.family import DuplicateFamilyError, FamilyError

with penzo.client(":memory:") as client:
    try:
        client.family.create("Smith", "short")
    except DuplicateFamilyError:
        print("That name is taken.")
    except FamilyError as error:
        print(error)  # Password is too short.
```

## Add-ons

A paid package registers a class under the `penzo.addons` entry-point group. Penzo creates it with a
host object, or `None` for an in-memory database, and asks it for `family_limit()`: a positive
number, or `None` for no limit.

```python
class ProAddon:
    def __init__(self, host: object | None) -> None:
        self.host = host

    def family_limit(self) -> int | None:
        return 1 if self.host is None else 5
```

A real add-on returns 1 when it is not licensed.
