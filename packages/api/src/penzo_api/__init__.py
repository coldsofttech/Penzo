"""The HTTP API of Penzo, built with FastAPI."""

__version__ = "0.1.0"

from penzo_api._state import lock_all

__all__ = ["__version__", "lock_all"]
