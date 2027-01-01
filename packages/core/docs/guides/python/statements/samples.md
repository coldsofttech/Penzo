# Statement samples

These functions are what an add-on uses to make a masked sample of a statement Penzo cannot read.
The masking itself is part of Penzo Pro.

| Function | Returns |
| --- | --- |
| `statement_layout(data, password=None)` | Each PDF page's width, height and positioned words |
| `statement_cells(data)` | A CSV file's delimiter and the cells of every line |
| `statement_tables(data, password=None, month_first=False)` | The columns and rows Penzo reads, one table for each account in the file |
| `statement_words()` | The words bank profiles and importer settings look for |
| `support_email()` | The address a sample is sent to |

All are imported from `penzo.importers`. Those given a file raise `StatementError` when it cannot
be read.

```python
from penzo.importers import statement_tables

csv = b"Date,Description,Amount\n02/03/2026,Corner Shop,-4.20\n"
columns, rows = statement_tables(csv)[0]
print(columns)  # ['Date', 'Description', 'Amount']
```
