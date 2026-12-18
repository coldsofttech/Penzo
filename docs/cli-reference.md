# `penzo-cli`

Example command line tool built on <span style="font-weight: bold">penzo_package</span>.

**Usage**:

```console
$ penzo-cli [OPTIONS] COMMAND [ARGS]...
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

* `hello`: Print a greeting.
* `info`: Show version and environment details.

## `penzo-cli hello`

Print a greeting.

**Usage**:

```console
$ penzo-cli hello [OPTIONS] [name]
```

**Arguments**:

* `name`: Who to greet.  [default: world]

**Options**:

* `--json`: Output as JSON.
* `--help`: Show this message and exit.

## `penzo-cli info`

Show version and environment details.

**Usage**:

```console
$ penzo-cli info [OPTIONS]
```

**Options**:

* `--json`: Output as JSON.
* `--help`: Show this message and exit.
