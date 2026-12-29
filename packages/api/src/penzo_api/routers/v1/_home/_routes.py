"""What the home page shows that no other list has."""

from fastapi import APIRouter

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._home._models import (
    _GettingStarted,
    _HiddenCurrencies,
    _TotalCurrencies,
)

router = APIRouter(route_class=_CoreRoute, tags=["home"])


@router.get("/getting-started", summary="The signed-in profile's first steps")
def get_getting_started(signed_in: _SignedInDep) -> _GettingStarted:
    """Once every step is done, ``finished`` stays true and there are no steps."""
    return _GettingStarted.model_validate(signed_in.session.getting_started())


@router.get("/total-currencies", summary="Currencies with total cards, and the hidden ones")
def get_total_currencies(signed_in: _SignedInDep) -> _TotalCurrencies:
    """Without Pro, ``available`` is false and nothing is hidden."""
    return _TotalCurrencies.model_validate(signed_in.session.total_currencies())


@router.put("/total-currencies/hidden", status_code=204, summary="Hide currencies' total cards")
def put_hidden_total_currencies(body: _HiddenCurrencies, signed_in: _SignedInDep) -> None:
    """Needs Pro. A currency not named is shown."""
    signed_in.session.set_hidden_total_currencies(body.currencies)
