# Diagnostics

`penzo.diagnostics` describes an installation, to send when something goes wrong. It needs no
family, and the report holds no financial data, names, dates of birth or folder paths.

```python
import penzo

report = penzo.diagnostics.run("penzo-data")  # leave the folder out for your user data folder
print(report.text)

for check in report.checks:
    print(check.name, check.ok, check.detail)
```

`client.diagnostics()` returns the same report for a client's data folder.

## The report

`run()` returns a `Diagnostics`:

| Field | What it holds |
| --- | --- |
| `penzo_version`, `python_version`, `system` | What is installed, and on which system. |
| `webview2_version` | The WebView2 runtime on Windows, otherwise `None`. |
| `schema_version` | The database version, or `None` if it is not known. |
| `plan`, `license_status` | `free` or the type of your licence, and its status. |
| `addons` | The features the add-ons bring. |
| `checks` | A `DiagnosticsCheck` for each thing checked: `name`, `ok` and `detail`. |
| `text` | The whole report as plain text, to copy or save. |

## Third-party licences

```python
for package in penzo.diagnostics.licenses():
    print(package.name, package.version, package.license)
```

Each `ThirdPartyLicense` also has the licence `text`. In a frozen app the list is empty.
