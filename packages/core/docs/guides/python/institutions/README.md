# Institutions

An **institution** is whoever holds your money or lends it to you: a bank, a building society or a
company. `Institution`, imported from `penzo.institutions`, lists well known ones, so you
don't have to type their names. An [account](../accounts/README.md)'s institution is free text, so any other name
works too.

## Pages

| Page | What it covers |
| --- | --- |
| [Use an institution](using.md) | Use an institution, Use any other institution |
| [Your own institutions](own.md) | Add your own institutions, Review what waits for approval, Errors, Pro institutions |

## Supported institutions

| Region or use | Members |
| --- | --- |
| UK | `MONZO`, `HSBC`, `BARCLAYS`, `LLOYDS`, `NATWEST` |
| India | `HDFC`, `ICICI`, `SBI`, `AXIS`, `KOTAK` |
| US | `BANK_OF_AMERICA`, `WELLS_FARGO`, `CITI` |
| UK and US | `CAPITAL_ONE`, `CHASE` |

Pro adds more. They have no `Institution` member: `session.institutions.list()` returns them by name
when licensed.

An institution being listed does not mean Penzo knows how its statements are laid out; see
[Import statements](../statements/columns.md#banks-with-a-known-layout).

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

Next: [Use an institution](using.md)
