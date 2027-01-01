"""The log settings of this installation, for family admins."""

from fastapi import APIRouter
from penzo.logs import LogSettings

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._logs._models import _LogSettings

router = APIRouter(route_class=_CoreRoute, tags=["logs"])


@router.get("/log-settings", summary="Get the log settings")
def get_log_settings(client: _ClientDep, signed_in: _SignedInDep) -> _LogSettings:
    """Only a family admin may see them."""
    signed_in.session.require_admin()
    return _LogSettings.model_validate(client.log_settings())


@router.put("/log-settings", summary="Change the log settings")
def set_log_settings(
    wanted: _LogSettings, client: _ClientDep, signed_in: _SignedInDep
) -> _LogSettings:
    """They apply at once, to every family on this installation. Only a family admin may."""
    signed_in.session.require_admin()
    client.set_log_settings(LogSettings(wanted.mode, wanted.keep_days, wanted.max_mb))
    return wanted
