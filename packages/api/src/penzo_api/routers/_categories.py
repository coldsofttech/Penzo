"""Categories and merchants. What a member adds waits for the admin."""

from fastapi import APIRouter, status

from penzo_api._category_schemas import (
    _Category,
    _CategoryCreate,
    _Merchant,
    _MerchantCreate,
    _MerchantUpdate,
    _Name,
)
from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers._category_review import _add_review_routes

router = APIRouter(route_class=_CoreRoute, tags=["categories"])

_add_review_routes(router, "/categories", "categories", lambda session: session.categories)
_add_review_routes(router, "/merchants", "merchants", lambda session: session.merchants)


@router.get("/categories", summary="List categories")
def list_categories(signed_in: _SignedInDep) -> list[_Category]:
    """Return the categories and subcategories the profile can use."""
    return [_Category.model_validate(each) for each in signed_in.session.categories.list()]


@router.post("/categories", summary="Add a category", status_code=status.HTTP_201_CREATED)
def create_category(body: _CategoryCreate, signed_in: _SignedInDep) -> _Category:
    """Add a category, or a subcategory of ``parent_id``."""
    info = signed_in.session.categories.create(body.name, parent_id=body.parent_id, type=body.type)
    return _Category.model_validate(info)


@router.patch("/categories/{category_id}", summary="Rename a category")
def rename_category(category_id: str, body: _Name, signed_in: _SignedInDep) -> _Category:
    """Only the admin may rename a shared category."""
    info = signed_in.session.categories.rename(category_id, body.name)
    return _Category.model_validate(info)


@router.delete(
    "/categories/{category_id}",
    summary="Remove a category",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(category_id: str, signed_in: _SignedInDep) -> None:
    """Remove it with its subcategories and rules. Only the admin may remove a shared one."""
    signed_in.session.categories.delete(category_id)


@router.get("/merchants", summary="List merchants")
def list_merchants(signed_in: _SignedInDep) -> list[_Merchant]:
    """Return the merchants the family added."""
    return [_Merchant.model_validate(each) for each in signed_in.session.merchants.list()]


@router.post("/merchants", summary="Add a merchant", status_code=status.HTTP_201_CREATED)
def create_merchant(body: _MerchantCreate, signed_in: _SignedInDep) -> _Merchant:
    """Add a merchant and its category."""
    info = signed_in.session.merchants.create(body.name, body.category_id)
    return _Merchant.model_validate(info)


@router.patch("/merchants/{merchant_id}", summary="Change a merchant")
def update_merchant(merchant_id: str, body: _MerchantUpdate, signed_in: _SignedInDep) -> _Merchant:
    """Only the admin may change a shared merchant."""
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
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
