"""Rules that choose a category."""

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._categories._review import (
    _add_review_routes,
)
from penzo_api.schemas.v1._categories._models import (
    _Categorisation,
    _Describe,
    _Rule,
    _RuleBody,
)

router = APIRouter(route_class=_CoreRoute, tags=["category rules"])

_add_review_routes(
    router, "/category-rules", "rules", lambda session: session.category_rules, merge=False
)


@router.get("/category-rules", summary="List category rules")
def list_rules(signed_in: _SignedInDep) -> list[_Rule]:
    """Return the rules the profile can use, its own first."""
    return [_Rule.model_validate(each) for each in signed_in.session.category_rules.list()]


@router.post("/category-rules", summary="Add a rule", status_code=status.HTTP_201_CREATED)
def create_rule(body: _RuleBody, signed_in: _SignedInDep) -> _Rule:
    """Add a rule. It needs a merchant or some text."""
    info = signed_in.session.category_rules.create(**body.model_dump())
    return _Rule.model_validate(info)


@router.put("/category-rules/{rule_id}", summary="Replace a rule")
def update_rule(rule_id: str, body: _RuleBody, signed_in: _SignedInDep) -> _Rule:
    """Only the admin may change a shared rule."""
    info = signed_in.session.category_rules.update(rule_id, **body.model_dump())
    return _Rule.model_validate(info)


@router.delete(
    "/category-rules/{rule_id}",
    summary="Remove a rule",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_rule(rule_id: str, signed_in: _SignedInDep) -> None:
    """Only the admin may remove a shared rule."""
    signed_in.session.category_rules.delete(rule_id)


@router.post("/category-rules/categorise", summary="Choose a category")
def categorise(body: _Describe, signed_in: _SignedInDep) -> _Categorisation:
    """Say which category a statement description gets, and why."""
    info = signed_in.session.category_rules.categorise(
        body.description, amount=body.amount, account_id=body.account_id
    )
    return _Categorisation.model_validate(info)
