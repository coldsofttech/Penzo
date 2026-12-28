"""What the home page shows that no other list has."""

from fastapi import APIRouter

from penzo_api._deps import _SignedInDep
from penzo_api._home_schemas import _GettingStarted
from penzo_api._routing import _CoreRoute

router = APIRouter(route_class=_CoreRoute, tags=["home"])


@router.get("/getting-started", summary="The signed-in profile's first steps")
def get_getting_started(signed_in: _SignedInDep) -> _GettingStarted:
    """Once every step is done, ``finished`` stays true and there are no steps."""
    return _GettingStarted.model_validate(signed_in.session.getting_started())
