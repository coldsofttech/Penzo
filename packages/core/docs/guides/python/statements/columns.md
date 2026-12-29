# Columns and banks

## How columns are worked out

`read` takes the first of these that applies:

1. The `mapping` you give it, such as a [saved format](formats.md)'s.
2. The layout Penzo knows for the account's bank.
3. The headings, when the date, description and amount are recognised.

Otherwise it raises `MappingRequiredError`, which has the file's `columns` and a `sample` of its
rows. Build a `ColumnMapping` from them and read again.

```python
from penzo.importers import ColumnMapping, MappingRequiredError

try:
    staged = session.importers.read(account.id, data, file_name="export.csv")
except MappingRequiredError as error:
    print(error.columns)  # ['When', 'What', 'How much']
    mapping = ColumnMapping(date="When", description="What", amount="How much")
    staged = session.importers.read(account.id, data, file_name="export.csv", mapping=mapping)
```

| On a `ColumnMapping` | What it holds |
| --- | --- |
| `date`, `description` | The columns' headings. Both are needed. |
| `amount` | One column with money in and out. Give this, or `debit` and `credit`. |
| `debit`, `credit` | Money out and money in, in their own columns. |
| `balance`, `transaction_id` | The running balance and the bank's ID, if the file has them. |
| `flag`, `credit_values` | A column such as `Dr`/`Cr`, and what it holds for money in. |
| `date_format`, `decimal` | A `strptime` format and `"."` or `","`. Worked out when not given. |
| `invert` | Flips the sign of `amount`, for files that show spending as positive. |
| `fill_dates` | A row with no date takes the date of the row above. |

`StagedImport` also has `file_type`, `"csv"` or `"pdf"`, and `sample`, the file's first rows as
text, to check the columns against.

### Banks with a known layout

| Country | Banks |
| --- | --- |
| UK | American Express, Barclaycard, Barclays, Capital One, Chase, Halifax, HSBC, Ikano, Lloyds, MBNA, Monzo, Nationwide, NatWest, Revolut, Santander, Starling, Tide |
| India | American Express, Axis, HDFC, ICICI, Kotak, SBI |
| US | American Express, Bank of America, Capital One, Chase, Citi, Wells Fargo |

Not every account type is covered for every bank, and banks change their exports. These layouts
have not been checked against real statements, and Chase UK's is a guess. Always check the rows
before saving. A file with no heading row, as Wells Fargo's has, gets the headings `Date`,
`Amount`, `Marker`, `Check number` and `Description`.
