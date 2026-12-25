"""The add-on API of Penzo: the contract between the product and its licensed add-ons."""

from penzo_addon_api._adapters import client_licensing, host_licensing
from penzo_addon_api._errors import AddonError, AddonLicenseError
from penzo_addon_api._licensing import Licensing
from penzo_addon_api._settings import JsonSettings
from penzo_addon_api._source import LicensingSource

__version__ = "0.1.0"
__all__ = [
    "AddonError",
    "AddonLicenseError",
    "JsonSettings",
    "Licensing",
    "LicensingSource",
    "__version__",
    "client_licensing",
    "host_licensing",
]
