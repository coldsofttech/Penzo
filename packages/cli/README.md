# penzo-cli

The command line of Penzo.

## Requirements

It needs Python 3.11 or newer.

## Use it

```bash
penzo-cli --help
penzo-cli info            # version and environment details
penzo-cli info --json     # the same, as JSON
penzo-cli hello Ada       # print a greeting
```

`python -m penzo_cli` does the same as `penzo-cli`.

## Options

Put these before the command, for example `penzo-cli --verbose info`.

| Option | Environment variable | What it does |
| --- | --- | --- |
| `--version`, `-V` | | Show the version. |
| `--verbose`, `-v` | `PENZO_CLI_VERBOSE` | Show extra detail. |
| `--quiet`, `-q` | `PENZO_CLI_QUIET` | Only show errors. |
| `--no-color` | `PENZO_CLI_NO_COLOR` | Turn colored output off. |

## License

Apache License 2.0. See [LICENSE](LICENSE).
