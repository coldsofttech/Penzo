"""The signed-in profile's notifications."""

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._notifications._models import (
    _Notification,
)

router = APIRouter(route_class=_CoreRoute, tags=["notifications"])


@router.get("/notifications", summary="List notifications")
def list_notifications(signed_in: _SignedInDep) -> list[_Notification]:
    """Open ones first, then newest first. Resolved ones are kept as history."""
    found = signed_in.session.notifications.list()
    return [_Notification.model_validate(each) for each in found]


@router.post(
    "/notifications/read",
    summary="Mark every notification as read",
    status_code=status.HTTP_204_NO_CONTENT,
)
def read_all(signed_in: _SignedInDep) -> None:
    signed_in.session.notifications.mark_all_read()


@router.post(
    "/notifications/{notification_id}/read",
    summary="Mark a notification as read",
    status_code=status.HTTP_204_NO_CONTENT,
)
def read_one(notification_id: str, signed_in: _SignedInDep) -> None:
    signed_in.session.notifications.mark_read(notification_id)
