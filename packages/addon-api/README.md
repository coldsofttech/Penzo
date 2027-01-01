# penzo-addon-api

The contract between [Penzo](https://github.com/coldsofttech/Penzo) and its licensed add-ons:
the base errors add-on errors derive from, and the adapters that tell an add-on where the licence is
kept and whether paid features are enabled.

It has no dependencies, makes no network calls and never imports an add-on. It does not decide what a
licence unlocks. It needs Python 3.11 or later.

## Install

The package is not on PyPI. Download the wheel from a
[Penzo release](https://github.com/coldsofttech/Penzo/releases) and install it:

```sh
pip install penzo_addon_api-<version>-py3-none-any.whl
```

In your add-on, depend on `penzo-addon-api>=0.1,<2`.

## Use

Penzo passes your add-on a host object. Turn it into licensing and ask what you need:

```python
from penzo_addon_api import AddonLicenseError, host_licensing

licensing = host_licensing(host, "my-addon")
if not licensing.enabled():
    raise AddonLicenseError("Paid features are turned off.")

licence = licensing.settings().get("my-licence")
revoked = licensing.revoked_license_ids()
now = licensing.trusted_now()  # None means use the local clock
```

Checking the licence itself is up to your add-on. Derive its errors from `AddonError`, and its
licence error from `AddonLicenseError` too.

## More

- [Architecture](https://github.com/coldsofttech/Penzo/blob/main/packages/addon-api/docs/architecture.md):
  what the host provides and how the settings file behaves.
- [Development](https://github.com/coldsofttech/Penzo/blob/main/packages/addon-api/docs/development.md)
- [Changelog](https://github.com/coldsofttech/Penzo/blob/main/packages/addon-api/CHANGELOG.md)
