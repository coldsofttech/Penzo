"""Categories and merchants. What a member adds waits for the admin."""

from fastapi import APIRouter, status

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._categories._review import (
    _add_review_routes,
)
from penzo_api.schemas.v1._categories._models import (
    _Category,
    _CategoryCreate,
    _CategoryPlan,
    _CategoryUpdate,
    _Icon,
    _Merchant,
    _MerchantCreate,
    _MerchantPlan,
    _MerchantType,
    _MerchantUpdate,
)

router = APIRouter(route_class=_CoreRoute, tags=["categories"])

_add_review_routes(router, "/categories", "categories", lambda session: session.categories)
_add_review_routes(router, "/merchants", "merchants", lambda session: session.merchants)


@router.get("/icons", summary="List icons")
def list_category_icons(signed_in: _SignedInDep) -> list[_Icon]:
    """Return the icons a category can show, with their search words."""
    locked = signed_in.session.categories.locked_icons()
    return [
        _Icon(
            name=each.name,
            categories=list(each.categories),
            tags=list(each.tags),
            premium=each.premium,
            locked=each.name in locked,
        )
        for each in signed_in.session.categories.icons()
    ]


@router.get("/categories", summary="List categories")
def list_categories(signed_in: _SignedInDep) -> list[_Category]:
    """Return the categories and subcategories the profile can use."""
    return [_Category.model_validate(each) for each in signed_in.session.categories.list()]


@router.get("/categories/plan", summary="Get the category limits")
def category_plan(signed_in: _SignedInDep) -> _CategoryPlan:
    """Return the plan's limits. Null is no limit."""
    categories = signed_in.session.categories
    return _CategoryPlan(
        custom_limit=categories.custom_limit(), subcategory_limit=categories.subcategory_limit()
    )


@router.post("/categories", summary="Add a category", status_code=status.HTTP_201_CREATED)
def create_category(body: _CategoryCreate, signed_in: _SignedInDep) -> _Category:
    """Add a category, or a subcategory of ``parent_id``."""
    info = signed_in.session.categories.create(
        body.name, parent_id=body.parent_id, type=body.type, icon=body.icon
    )
    return _Category.model_validate(info)


@router.patch("/categories/{category_id}", summary="Rename a category")
def rename_category(category_id: str, body: _CategoryUpdate, signed_in: _SignedInDep) -> _Category:
    """Change the name and icon. Only the admin may change a shared category."""
    info = signed_in.session.categories.rename(category_id, body.name, icon=body.icon)
    return _Category.model_validate(info)


@router.delete(
    "/categories/{category_id}",
    summary="Remove a category",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(category_id: str, signed_in: _SignedInDep, into: str | None = None) -> None:
    """Remove it with its subcategories. Only the admin may remove a shared one.

    A subcategory's transactions and rules move to its category, and a category's to
    ``into``. Without ``into``, transactions become Uncategorised and the rules are removed.
    """
    signed_in.session.categories.delete(category_id, into=into)


@router.get("/merchant-types", summary="List merchant types")
def list_merchant_types(signed_in: _SignedInDep) -> list[_MerchantType]:
    """Return the types a merchant can have, and whether each can be chosen."""
    return [_MerchantType.model_validate(each) for each in signed_in.session.merchants.types()]


@router.get("/merchants", summary="List merchants")
def list_merchants(signed_in: _SignedInDep) -> list[_Merchant]:
    """Return the merchants the family added."""
    return [_Merchant.model_validate(each) for each in signed_in.session.merchants.list()]


@router.get("/merchants/plan", summary="Get the merchant limit")
def merchant_plan(signed_in: _SignedInDep) -> _MerchantPlan:
    """Return the plan's limit on own merchants (null is none) and whether keywords can be added."""
    merchants = signed_in.session.merchants
    return _MerchantPlan(
        custom_limit=merchants.custom_limit(), keywords=merchants.keywords_allowed()
    )


@router.post("/merchants", summary="Add a merchant", status_code=status.HTTP_201_CREATED)
def create_merchant(body: _MerchantCreate, signed_in: _SignedInDep) -> _Merchant:
    """Add a merchant and its category."""
    info = signed_in.session.merchants.create(
        body.name,
        body.category_id,
        type=body.type,
        region=body.region,
        added_keywords=body.added_keywords,
    )
    return _Merchant.model_validate(info)


@router.patch("/merchants/{merchant_id}", summary="Change a merchant")
def update_merchant(merchant_id: str, body: _MerchantUpdate, signed_in: _SignedInDep) -> _Merchant:
    """Only the admin may change a shared merchant."""
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    # A null clears these.
    for field in ("type", "region"):
        if field in body.model_fields_set:
            changes[field] = getattr(body, field)
    info = signed_in.session.merchants.update(merchant_id, **changes)
    return _Merchant.model_validate(info)


@router.delete(
    "/merchants/{merchant_id}",
    summary="Remove a merchant",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_merchant(merchant_id: str, signed_in: _SignedInDep) -> None:
    """Only the admin may remove a shared merchant."""
    signed_in.session.merchants.delete(merchant_id)
