# penzo-addon-api

The contract between [Penzo](https://github.com/coldsofttech/Penzo) and its licensed add-ons:
the base errors add-on errors derive from, and the adapters that tell an add-on where the licence is
kept and whether paid features are enabled.

It has no dependencies, makes no network calls and never imports an add-on. It does not decide what a
licence unlocks. Add-on developers pin `penzo-addon-api>=0.1,<2`; the wheel is attached to each
Penzo release on GitHub.

```python
from penzo_addon_api import AddonError, AddonLicenseError, host_licensing
```
