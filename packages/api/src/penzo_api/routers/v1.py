"""Version 1 of the API, served under ``/api/v1``."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from penzo_api.auth import Principal, authenticate
from penzo_api.routers import (
    _accounts,
    _addons,
    _categories,
    _category_rules,
    _families,
    _feed,
    _home,
    _import_jobs,
    _importers,
    _institutions,
    _license,
    _links,
    _notifications,
    _profiles,
    _session,
    _transactions,
)
from penzo_api.schemas import WhoAmIResponse

# Every route needs the caller to be authenticated: by API key, or by Cornea when embedded.
router = APIRouter(
    dependencies=[Depends(authenticate)],
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Authentication failed."}},
)
router.include_router(_addons.router)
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


@router.get("/whoami", summary="Show the caller", tags=["v1"])
def whoami(principal: Annotated[Principal, Depends(authenticate)]) -> WhoAmIResponse:
    """Return the authenticated caller."""
    return WhoAmIResponse(subject=principal.subject, method=principal.method)
