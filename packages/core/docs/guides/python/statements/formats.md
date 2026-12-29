# Saved formats

A saved format keeps a mapping so the family sets a bank's columns up once. It can be for one
bank, one account type, both or neither.

```python
formats = session.importers.formats
staged = session.importers.read(account.id, statement, file_name="september.csv")

saved = formats.save(
    account.id,
    "HSBC current",
    staged.mapping,
    staged.columns,
    institution="HSBC",
    account_type="current",
)
print([f.name for f in formats.list(account.id)])  # those that suit this account

statement_format = formats.list(account.id)[0]
staged = session.importers.read(
    account.id, statement, file_name="september.csv", mapping=statement_format.mapping
)
formats.rename(saved.id, "HSBC bills")
formats.delete(saved.id)
```

A format is for CSV files unless you save it with `file_type="pdf"`, and its `file_type` says
which. `list` returns both kinds, so offer only those matching the file.

`read` does not pick a saved format by itself: pass its `mapping`. Juniors can use formats but
not create them, and only a format's creator or the admin can change or delete it. `formats.all()`
lists every format, for the admin, and `formats.can_save()` says whether this profile may save.

`session.importers` is an `Importers` and `formats` a `StatementFormats`. Each saved format is a
`StatementFormat`: `id`, `name`, `institution`, `account_type`, `columns`, `mapping`, `editable`
and `file_type`.
