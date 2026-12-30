"""Facts about this installation."""

from fastapi import APIRouter

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._diagnostics._models import _Diagnostics

router = APIRouter(route_class=_CoreRoute, tags=["diagnostics"])


@router.get("/diagnostics", summary="Check this installation")
def get_diagnostics(client: _ClientDep, signed_in: _SignedInDep) -> _Diagnostics:
    """The report holds no financial or personal data."""
    return _Diagnostics.model_validate(client.diagnostics())
