"""The admin's approval routes, the same for categories, merchants and rules."""

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api.schemas.v1._categories._models import (
    _Merge,
    _Pending,
)

__all__: list[str] = []


def _add_review_routes(
    router: APIRouter, path: str, label: str, pick: Callable[[Any], Any], *, merge: bool = True
) -> None:
    """Add ``pending``, ``approve``, ``dismiss`` and ``merge`` under ``path``."""
    name = path.strip("/").replace("-", "_")

    def pending(signed_in: _SignedInDep) -> list[_Pending]:
        return [_Pending.model_validate(each) for each in pick(signed_in.session).pending()]

    def approve(item_id: str, signed_in: _SignedInDep) -> None:
        pick(signed_in.session).approve(item_id)

    def dismiss(item_id: str, signed_in: _SignedInDep) -> None:
        pick(signed_in.session).dismiss(item_id)

    def merge_into(item_id: str, body: _Merge, signed_in: _SignedInDep) -> None:
        pick(signed_in.session).merge(item_id, body.into)

    router.add_api_route(
        f"{path}/pending",
        pending,
        methods=["GET"],
        name=f"list_pending_{name}",
        summary=f"List {label} waiting for approval",
        description="Admin only. What other profiles added, newest first.",
    )
    actions: list[tuple[str, Callable[..., None], str]] = [
        ("approve", approve, f"Admin only. Let the whole family use one of the {label}."),
        ("dismiss", dismiss, "Admin only. Leave it with the profile that added it."),
    ]
    if merge:
        actions.append(("merge", merge_into, "Admin only. Replace it with a shared one."))
    for action, endpoint, description in actions:
        router.add_api_route(
            f"{path}/{{item_id}}/{action}",
            endpoint,
            methods=["POST"],
            name=f"{action}_{name}",
            summary=f"{action.title()} pending {label}",
            description=description,
            status_code=status.HTTP_204_NO_CONTENT,
        )
