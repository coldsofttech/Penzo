# Architecture

How the `penzo-cli` package is put together. For using it, see the [command line guide](guides/cli.md).

## Overview

`penzo-cli` is a command line tool built with [Typer](https://typer.tiangolo.com/) and
[Rich](https://rich.readthedocs.io/). It only parses input and shows output; business logic belongs
in the `penzo` library.

## Modules

```text
packages/cli/src/penzo_cli/
  __init__.py   the version
  __main__.py   python -m penzo_cli
  cli.py        the Typer app, global options, commands and run()
  output.py     the Rich consoles
```

## Output conventions

- Results go to stdout, so they can be piped. Errors and extra detail go to stderr.
- `--json` prints a single JSON document to stdout, even with `--quiet`.

## Errors

`run()` in `cli.py` prints a one-line message and a hint for an unexpected error, and shows a
traceback only with `--verbose`. Local variables are never shown, because they can contain secrets.

## Packaging

With `PYD_BUILD=1`, `setup.py` compiles the package with Nuitka. The version lives in one place,
`__version__` in `penzo_cli/__init__.py`. Changes are recorded in the [changelog](../CHANGELOG.md).
