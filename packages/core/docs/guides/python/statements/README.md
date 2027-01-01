# Import statements

`session.importers` reads a CSV or digital PDF bank statement into one of the signed-in profile's
[accounts](../accounts/README.md). Reading saves nothing: you get the rows back to check, then
`commit` saves them.

## Pages

| Page | What it covers |
| --- | --- |
| [PDF statements](pdf.md) | Passwords, missing years and several accounts |
| [Columns and banks](columns.md) | How columns are worked out, and known banks |
| [Rows and saving](saving.md) | Checking rows, saving and errors |
| [Saved formats](formats.md) | Setting a bank's columns up once |
| [Statement samples](samples.md) | What an add-on uses to make a sample for support |

## Read, check and save

This example follows on from [Add accounts](../accounts/adding.md).

```python
import penzo
from penzo.accounts import AccountType
from penzo.countries import Country
from penzo.institutions import Institution
from penzo.money import Currency

statement = b"""Date,Type,Description,Paid out,Paid in,Balance
01 Sep 25,,BALANCE BROUGHT FORWARD,,,450.20
02 Sep 25,DD,COUNCIL TAX,142.00,,308.20
05 Sep 25,CR,SALARY,,2100.00,2408.20
"""

with penzo.client() as client:
    with client.families.login("Smith", "green-lantern-evening") as session:
        account = session.accounts.create(
            "Bills",
            AccountType.CURRENT,
            Currency.GBP,
            institution=Institution.HSBC,
            country=Country.GB,
        )

        staged = session.importers.read(account.id, statement, file_name="september.csv")
        for row in staged.rows:
            print(row.date, row.description, row.amount_minor)

        summary = session.importers.commit(staged)
        print(summary.saved)  # 2
```

`source` is the file's contents as `bytes`, with `file_name`, or its path. A file may be up to
10 MB and 20,000 rows, and a PDF up to 200 pages. Whether it is a CSV or a PDF is worked out from
its contents.
