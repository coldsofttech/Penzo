"""Request and response models for suggested transfers and refund links."""

import datetime as dt

from pydantic import BaseModel, ConfigDict, Field

from penzo_api.schemas.v1._transactions._models import (
    _Transaction,
)


class _TransferSuggestion(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    out_id: str
    in_id: str
    date: dt.date
    in_date: dt.date
    from_account_name: str
    to_account_name: str
    from_description: str
    to_description: str
    amount_minor: int
    currency: str
    card_payment: bool
    to_family: bool


class _TransferSuggestions(BaseModel):
    available: bool = Field(description="Whether the plan suggests transfers.")
    days: int
    items: list[_TransferSuggestion]


class _TransferPair(BaseModel):
    out_id: str = Field(max_length=36)
    in_id: str = Field(max_length=36)


class _TransferDays(BaseModel):
    days: int = Field(ge=0, le=14)


class _RefundCandidates(BaseModel):
    available: bool = Field(description="Whether the plan links refunds.")
    items: list[_Transaction]


class _RefundLink(BaseModel):
    payment_id: str = Field(max_length=36)
