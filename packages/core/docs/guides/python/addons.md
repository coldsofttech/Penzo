# Add-ons

Add-ons are separate packages that add Pro features to `penzo`. They are not on PyPI, and Penzo does
not download or install them.

## Get the packages

Email [2sho5cq97@mozmail.com](mailto:2sho5cq97@mozmail.com) to ask for the add-ons. Say which
Python version and operating system you use. You will be sent the packages to install.

## Install

Install the packages you were sent into the same environment as `penzo`:

```bash
pip install path/to/package.whl
```

Restart your application afterwards, so that `penzo` picks them up. There is nothing to import or
register: installed add-ons are found automatically.

## Unlock

Add-ons stay locked until you set a licence. See [Licensing](licensing.md) to request and set one,
then check what is unlocked:

```python
import penzo

with penzo.client() as client:
    for feature in client.license.status().features:
        print(feature.name, feature.unlocked)
```

An empty list means no add-on is installed in this environment.
