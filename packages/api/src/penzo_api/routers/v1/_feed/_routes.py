"""Updates to bank profiles and new releases, from the signed feed."""

from fastapi import APIRouter

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._feed._models import (
    _Feed,
    _FeedSettings,
)

router = APIRouter(route_class=_CoreRoute, tags=["feed"])


@router.get("/feed", summary="Get the update settings")
def get_feed(client: _ClientDep, signed_in: _SignedInDep) -> _Feed:
    """Return the settings. Nothing is downloaded."""
    return _Feed.model_validate(client.feed.status())


@router.put("/feed/settings", summary="Turn the check on start on or off (admin)")
def put_feed_settings(body: _FeedSettings, client: _ClientDep, signed_in: _SignedInDep) -> _Feed:
    signed_in.session.require_admin()
    return _Feed.model_validate(client.feed.set_auto_check(body.auto_check))


@router.post("/feed/check", summary="Check for updates (admin)")
def check_feed(client: _ClientDep, signed_in: _SignedInDep) -> _Feed:
    signed_in.session.require_admin()
    return _Feed.model_validate(client.feed.check())


@router.post("/feed/install", summary="Install bank profile updates (admin)")
def install_feed(client: _ClientDep, signed_in: _SignedInDep) -> _Feed:
    signed_in.session.require_admin()
    return _Feed.model_validate(client.feed.install())
