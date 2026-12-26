# Python guide

Everything an application needs is public in the `penzo` package, so you can build on it without
reaching into anything that starts with an underscore. Nothing here prints or exits; problems are
raised as exceptions.

## Installation

`penzo` needs Python 3.11 or newer. It is not published to PyPI yet. To use it from source:

```bash
cd packages/core
uv sync
```

## Client

Everything starts with a client. `penzo.client()` opens your data folder and brings it up to date.
Use it as a context manager, or call `close()`, which also logs out every family.

```python
import penzo

with penzo.client() as client:
    client.family.list()  # your families, oldest first
```

The folder is optional. Without a path, the client uses your user data folder (see
[architecture](../architecture.md#the-data-folder)). Pass one to keep the data somewhere else, for
example to try things out without touching your real data. A relative path starts from the folder
you run your script in.

```python
with penzo.client("penzo-data") as client:  # keeps everything in ./penzo-data
    client.family.list()
```

| On a `Client` | What it does |
| --- | --- |
| `family` | Creates, logs in to and manages families. |
| `close()` | Logs out every family and closes the data. |

A problem with a database file can raise SQLAlchemy or operating system errors.

## Next steps

[Families, profiles and sign-in](python/family.md) covers creating a family, signing in, profiles,
passwords, recovery and errors.
