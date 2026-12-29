"""The HTTP API of Penzo, built with FastAPI.

A host that serves the API inside its own process imports only from this module.
"""

from typing import TYPE_CHECKING

__version__ = "0.1.0"

from penzo_api._state import logout_all
from penzo_api.config import get_settings
from penzo_api.security import MAX_UPLOAD_BYTES, is_upload

if TYPE_CHECKING:
    from fastapi import APIRouter

__all__ = [
    "MAX_UPLOAD_BYTES",
    "__version__",
    "create_router",
    "get_settings",
    "is_upload",
    "logout_all",
]


def create_router() -> "APIRouter":
    """Return the version 1 routes, under ``/v1``, for a host that authenticates requests itself.

    No API key is checked, so mount it only behind the host's own authentication.
    """
    from fastapi import APIRouter

    from penzo_api.auth import embedded_principal
    from penzo_api.routers import v1

    router = APIRouter(prefix="/v1")
    router.include_router(v1._build_router(embedded_principal))
    return router
