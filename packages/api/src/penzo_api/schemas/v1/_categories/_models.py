"""Request and response models for categories, merchants and category rules."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from penzo.categories import CategoryType
from pydantic import BaseModel, ConfigDict, Field

_ICON = Field(default="tag", max_length=64, examples=["basket"])
_NAME = Field(max_length=200, examples=["Farm shops"])
_AMOUNT = Field(default=None, ge=0, examples=["50.00"])


_KEYWORDS = Field(default=None, max_length=50, examples=[["tesco metro"]])


class _Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class _Category(_Out):
    id: str
    name: str
    type: CategoryType
    parent_id: str | None
    system: bool
    shared: bool
    custom: bool
    icon: str


class _CategoryCreate(BaseModel):
    """A subcategory takes the type of its parent."""

    name: str = _NAME
    parent_id: str | None = None
    type: CategoryType = CategoryType.SPEND
    icon: str = _ICON


class _CategoryUpdate(BaseModel):
    """The icon stays as it is when left out."""

    name: str = _NAME
    icon: str | None = Field(default=None, max_length=64, examples=["basket"])


class _Icon(_Out):
    name: str
    categories: list[str]
    tags: list[str]
    premium: bool = False
    locked: bool = False


class _Name(BaseModel):
    name: str = _NAME


class _MerchantType(_Out):
    key: str
    name: str
    available: bool
    icon: str


class _Merchant(_Out):
    id: str
    name: str
    category_id: str | None
    shared: bool
    type: str | None
    system: bool
    region: str | None
    keywords: list[str]
    added_keywords: list[str]


class _MerchantCreate(BaseModel):
    name: str = _NAME
    category_id: str
    type: str | None = Field(default=None, max_length=40)
    region: str | None = Field(default=None, max_length=10)
    added_keywords: list[str] | None = _KEYWORDS


class _MerchantUpdate(BaseModel):
    """Fields left out are not changed. A ``type`` or ``region`` of null clears it."""

    name: str | None = Field(default=None, max_length=200)
    category_id: str | None = None
    type: str | None = Field(default=None, max_length=40)
    region: str | None = Field(default=None, max_length=10)
    added_keywords: list[str] | None = _KEYWORDS


class _RuleBody(BaseModel):
    """A rule needs at least one condition. Every condition set must match."""

    category_id: str
    merchant: str | None = Field(default=None, max_length=60)
    text: str | None = Field(default=None, max_length=100)
    min_amount: Decimal | None = _AMOUNT
    max_amount: Decimal | None = _AMOUNT
    account_id: str | None = None
    conditions: dict[str, Any] | None = None
    actions: dict[str, Any] | None = None
    enabled: bool = True


class _Rule(_Out):
    id: str
    category_id: str
    merchant: str | None
    text: str | None
    min_amount: Decimal | None
    max_amount: Decimal | None
    account_id: str | None
    shared: bool
    conditions: dict[str, Any]
    actions: dict[str, Any]
    enabled: bool


class _Pending(_Out):
    id: str
    name: str
    added_by: str
    added_at: datetime
    subcategory: bool


class _Merge(BaseModel):
    into: str


class _Describe(BaseModel):
    description: str = Field(max_length=500, examples=["CARD PAYMENT TO TESCO 1234"])
    amount: Decimal | None = None
    account_id: str | None = None


class _Categorisation(_Out):
    merchant: str
    category_id: str
    reason: str
    merchant_type: str | None


class _CategoryPlan(BaseModel):
    custom_limit: int | None
    subcategory_limit: int | None


class _MerchantPlan(BaseModel):
    custom_limit: int | None
    keywords: bool
