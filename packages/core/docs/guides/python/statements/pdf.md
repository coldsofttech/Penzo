# PDF statements

A PDF is read in the same way as a CSV. It has to be a digital PDF, as downloaded from the bank:
a scanned image cannot be read.

A large PDF takes a while, so `read` takes `progress`, called with the pages read so far and the
total, and `cancelled`, a function returning `True` to stop.

## Locked PDFs

A locked PDF raises `PasswordRequiredError`, both when no password is given and when the one given
is wrong. Read again with `password`. With `remember_password=True`, a password that opens the file
is kept for the account and tried the next time.

```python
from penzo.importers import PasswordRequiredError

try:
    staged = session.importers.read(account.id, "september.pdf")
except PasswordRequiredError:
    staged = session.importers.read(
        account.id, "september.pdf", password=typed_by_user, remember_password=True
    )

print(session.importers.has_password(account.id))  # True
session.importers.forget_password(account.id)
```

A remembered password is also forgotten when its account is removed.

### Dates without a year

A date such as `12 Jan` takes its year from the latest full date in the file. If the file has none,
`read` raises `YearRequiredError`; call it again with `year`, the year the statement ends in:

```python
from penzo.importers import YearRequiredError

try:
    staged = session.importers.read(account.id, "statement.pdf")
except YearRequiredError:
    staged = session.importers.read(account.id, "statement.pdf", year=2025)
```

### PDFs covering several accounts

Some statements cover more than one account, such as a personal account, a joint account and pots.
If more than one has transactions, `read` raises `SectionRequiredError`, whose `sections` are their
names. Read again with the one that belongs to this account.

```python
from penzo.importers import SectionRequiredError

try:
    staged = session.importers.read(account.id, "statement.pdf")
except SectionRequiredError as error:
    print(error.sections)  # the names to choose from
    staged = session.importers.read(account.id, "statement.pdf", section=error.sections[0])
```
