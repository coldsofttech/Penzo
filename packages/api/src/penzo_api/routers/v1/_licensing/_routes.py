"""The licence of this computer."""

from fastapi import APIRouter

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._licensing._models import (
    _License,
    _LicenseKey,
    _LicenseRequest,
    _LicenseTypeChoice,
    _Plans,
    _PlanUsage,
)

router = APIRouter(route_class=_CoreRoute, tags=["license"])


@router.get("/license", summary="Get the license status")
def get_license(client: _ClientDep, signed_in: _SignedInDep) -> _License:
    return _License.model_validate(client.license.status())


@router.post("/license/notice/dismiss", summary="Close the license expiry notice")
def dismiss_notice(client: _ClientDep, signed_in: _SignedInDep) -> _License:
    """It returns at the next threshold."""
    return _License.model_validate(client.license.dismiss_notice())


@router.get("/license/plans", summary="Compare Free and Pro (admin)")
def get_plans(client: _ClientDep, signed_in: _SignedInDep) -> _Plans:
    signed_in.session.require_admin()
    return _Plans.model_validate(client.license.plans())


@router.get("/license/usage", summary="How much of the plan's limits is used")
def get_usage(signed_in: _SignedInDep) -> list[_PlanUsage]:
    """A limit of null is no limit. Account figures are the signed-in profile's."""
    found = signed_in.session.plan_usage()
    return [_PlanUsage.model_validate(each) for each in found]


@router.put("/license", summary="Install a license key (admin)")
def put_license(body: _LicenseKey, client: _ClientDep, signed_in: _SignedInDep) -> _License:
    signed_in.session.require_admin()
    return _License.model_validate(client.license.set(body.key.get_secret_value()))


@router.delete("/license", summary="Remove the license key (admin)")
def delete_license(client: _ClientDep, signed_in: _SignedInDep) -> _License:
    signed_in.session.require_admin()
    return _License.model_validate(client.license.remove())


@router.post("/license/request", summary="Prepare a license request")
def request_license(
    body: _LicenseTypeChoice, client: _ClientDep, signed_in: _SignedInDep
) -> _LicenseRequest:
    """Return the device ID and the email to send. Nothing is sent."""
    return _LicenseRequest.model_validate(client.license.request(body.type))
