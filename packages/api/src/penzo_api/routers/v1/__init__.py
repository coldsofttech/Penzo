"""Version 1 of the API, served under ``/api/v1``."""

from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, status

from penzo_api.auth import Principal, authenticate
from penzo_api.routers.v1._accounts import _routes as _accounts
from penzo_api.routers.v1._addons import _routes as _addons
from penzo_api.routers.v1._categories import _categories as _categories
from penzo_api.routers.v1._categories import _rules as _category_rules
from penzo_api.routers.v1._diagnostics import _routes as _diagnostics
from penzo_api.routers.v1._exports import _routes as _exports
from penzo_api.routers.v1._families import _routes as _families
from penzo_api.routers.v1._feed import _routes as _feed
from penzo_api.routers.v1._guides import _routes as _guides
from penzo_api.routers.v1._home import _routes as _home
from penzo_api.routers.v1._importers import _files as _importers
from penzo_api.routers.v1._importers import _import_jobs as _import_jobs
from penzo_api.routers.v1._institutions import _routes as _institutions
from penzo_api.routers.v1._licensing import _routes as _license
from penzo_api.routers.v1._logs import _routes as _logs
from penzo_api.routers.v1._notifications import _routes as _notifications
from penzo_api.routers.v1._profiles import _routes as _profiles
from penzo_api.routers.v1._session import _routes as _session
from penzo_api.routers.v1._transactions import _links as _links
from penzo_api.routers.v1._transactions import _transactions as _transactions
from penzo_api.schemas.v1._session._models import WhoAmIResponse


def _build_router(principal: Callable[..., Principal] = authenticate) -> APIRouter:
    """Return the version 1 routes, with ``principal`` deciding who is calling."""
    # Every route needs the caller to be authenticated: by API key, or by the host.
    router = APIRouter(
        dependencies=[Depends(principal)],
        responses={status.HTTP_401_UNAUTHORIZED: {"description": "Authentication failed."}},
    )
    router.include_router(_addons.router)
    router.include_router(_guides.router)
    router.include_router(_families.router)
    router.include_router(_session.router)
    router.include_router(_profiles.router)
    router.include_router(_accounts.router)
    router.include_router(_links.router)
    router.include_router(_transactions.router)
    router.include_router(_importers.router)
    router.include_router(_import_jobs.router)
    router.include_router(_institutions.router)
    router.include_router(_categories.router)
    router.include_router(_category_rules.router)
    router.include_router(_notifications.router)
    router.include_router(_license.router)
    router.include_router(_feed.router)
    router.include_router(_home.router)
    router.include_router(_exports.router)
    router.include_router(_diagnostics.router)
    router.include_router(_logs.router)

    @router.get("/whoami", summary="Show the caller", tags=["v1"])
    def whoami(caller: Annotated[Principal, Depends(principal)]) -> WhoAmIResponse:
        """Return the authenticated caller."""
        return WhoAmIResponse(subject=caller.subject, method=caller.method)

    return router


router = _build_router()
