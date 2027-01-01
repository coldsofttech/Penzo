"""Penzo core package."""

__version__ = "0.1.0"

from penzo import diagnostics, logs
from penzo._client import Client, client
from penzo.money import Money, MoneyError

__all__ = ["Client", "Money", "MoneyError", "__version__", "client", "diagnostics", "logs"]
