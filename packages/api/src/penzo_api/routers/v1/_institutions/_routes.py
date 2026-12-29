"""The shipped institutions and the family's own. Only the admin can change the latter."""

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._institutions._models import (
    _Institution,
    _InstitutionCreate,
    _InstitutionPlan,
    _InstitutionUpdate,
    _PendingApproval,
    _PendingInstitution,
    _PendingMerge,
    _PendingName,
)

router = APIRouter(route_class=_CoreRoute, tags=["institutions"])


@router.get("/institutions", summary="List institutions")
def list_institutions(signed_in: _SignedInDep) -> list[_Institution]:
    """Return shipped and custom institutions, in name order."""
    return [_Institution.model_validate(info) for info in signed_in.session.institutions.list()]


@router.get("/institutions/plan", summary="Get the institution limits")
def institution_plan(signed_in: _SignedInDep) -> _InstitutionPlan:
    """Return how many custom institutions the plan allows. Null is no limit."""
    return _InstitutionPlan(custom_limit=signed_in.session.institutions.custom_limit())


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


@router.get("/institutions/pending", summary="List names waiting for approval")
def list_pending(signed_in: _SignedInDep) -> list[_PendingInstitution]:
    """Admin only. Names typed on accounts that are not listed yet, newest first."""
    waiting = signed_in.session.institutions.pending()
    return [_PendingInstitution.model_validate(each) for each in waiting]


@router.post(
    "/institutions/pending/approve",
    summary="Add a pending name",
    status_code=status.HTTP_201_CREATED,
)
def approve_pending(body: _PendingApproval, signed_in: _SignedInDep) -> _Institution:
    """Admin only. Add the name to the list; accounts using it follow."""
    info = signed_in.session.institutions.approve(
        body.pending, body.name, body.kind, country=body.country
    )
    return _Institution.model_validate(info)


@router.post(
    "/institutions/pending/merge",
    summary="Merge a pending name into a listed one",
    status_code=status.HTTP_204_NO_CONTENT,
)
def merge_pending(body: _PendingMerge, signed_in: _SignedInDep) -> None:
    """Admin only. Every account using the name takes the listed one."""
    signed_in.session.institutions.merge(body.pending, body.into)


@router.post(
    "/institutions/pending/dismiss",
    summary="Dismiss a pending name",
    status_code=status.HTTP_204_NO_CONTENT,
)
def dismiss_pending(body: _PendingName, signed_in: _SignedInDep) -> None:
    """Admin only. Accounts keep the name; it is not offered again."""
    signed_in.session.institutions.dismiss(body.pending)
