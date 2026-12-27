# Command line

`penzo-cli` is Penzo's command line.

## Running

```bash
penzo-cli --help                    # installed script
python -m penzo_cli                 # without relying on the script being on PATH
uvx --from Penzo penzo-cli --help   # one-off, no install
```

Global options go before the command name, for example `penzo-cli --verbose info`. A flag wins over
its environment variable, and boolean variables accept `1`, `true` and `yes`. `--verbose` and
`--quiet` cannot be combined. The standard `NO_COLOR` variable also turns colour off, and so does
piping the output.

## Commands

<!-- commands:start -->

The command line of <span style="font-weight: bold">Penzo</span>.

**Usage**:

```console
penzo-cli [OPTIONS] COMMAND [ARGS]...
```

**Options**:

* `-V, --version`: Show the version and exit.
* `-v, --verbose`: Show extra detail.  [env var: PENZO_CLI_VERBOSE]
* `-q, --quiet`: Only show errors.  [env var: PENZO_CLI_QUIET]
* `--no-color`: Disable colored output.  [env var: PENZO_CLI_NO_COLOR]
* `--install-completion`: Install completion for the current shell.
* `--show-completion`: Show completion for the current shell, to copy it or customize the installation.
* `--help`: Show this message and exit.

**Commands**:

* `info`: Show version and environment details.

### `penzo-cli info`

Show version and environment details.

**Usage**:

```console
penzo-cli info [OPTIONS]
```

**Options**:

* `--json`: Output as JSON.
* `--help`: Show this message and exit.

<!-- commands:end -->

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success. |
| `1` | The command failed, for example with an unexpected error. |
| `2` | Invalid usage, such as an unknown option or conflicting options. |

Expected failures print `Error: <message>` to stderr.
