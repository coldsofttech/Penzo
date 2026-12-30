# third_party_licences.py

A standalone developer script, not part of any published package. It writes
[docs/THIRD_PARTY_LICENSES.md](../../docs/THIRD_PARTY_LICENSES.md), the list of every package Penzo
depends on at run time, with its licence. Run it from the repository root.

```sh
uv run python tools/third_party_licences/third_party_licences.py          # write the list
uv run python tools/third_party_licences/third_party_licences.py --check  # fail if it is out of date
```

Run it after adding or removing a runtime dependency, and commit the result. A desktop test fails
while the list is out of date.

## Where the details come from

- The names come from `uv.lock` (for every operating system) and the front end's npm lockfile, so
  `--check` needs nothing to be installed.
- A Python licence is read from the installed package. For one that is not installed here, the
  licence already listed is kept, or `Unknown` for a new one.
- A package whose details name no licence is given one in `_UNDECLARED`, in the script.

`--check` compares package names only, not their licences.
