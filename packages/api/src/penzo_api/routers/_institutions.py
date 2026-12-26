"""The shipped institutions and the family's own. Only the admin can change the latter."""

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api._institution_schemas import (
    _Institution,
    _InstitutionCreate,
    _InstitutionSplit,
    _InstitutionUpdate,
)
from penzo_api._routing import _CoreRoute

router = APIRouter(route_class=_CoreRoute, tags=["institutions"])


@router.get("/institutions", summary="List institutions")
def list_institutions(signed_in: _SignedInDep) -> list[_Institution]:
    """Return shipped and custom institutions, in name order."""
    return [_Institution.model_validate(info) for info in signed_in.session.institutions.list()]


@router.post("/institutions", summary="Add an institution", status_code=status.HTTP_201_CREATED)
def create_institution(body: _InstitutionCreate, signed_in: _SignedInDep) -> _Institution:
    """Admin only. Add an institution that is missing from the list."""
    info = signed_in.session.institutions.create(body.name, body.kind, country=body.country)
    return _Institution.model_validate(info)


@router.patch("/institutions/{institution_id}", summary="Change an institution")
def update_institution(
    institution_id: str, body: _InstitutionUpdate, signed_in: _SignedInDep
) -> _Institution:
    """Admin only. Accounts using the institution follow a new name."""
    changes = body.model_dump(exclude_unset=True)
    return _Institution.model_validate(
        signed_in.session.institutions.update(institution_id, **changes)
    )


@router.delete(
    "/institutions/{institution_id}",
    summary="Delete an institution",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_institution(institution_id: str, signed_in: _SignedInDep) -> None:
    """Admin only. Accounts keep the name as text."""
    signed_in.session.institutions.delete(institution_id)


@router.post(
    "/institutions/{institution_id}/split",
    summary="Split an institution in two",
    status_code=status.HTTP_204_NO_CONTENT,
)
def split_institution(
    institution_id: str, body: _InstitutionSplit, signed_in: _SignedInDep
) -> None:
    """Admin only. Accounts move to the default, and their owners can change it."""
    signed_in.session.institutions.split(institution_id, body.into, default=body.default)
