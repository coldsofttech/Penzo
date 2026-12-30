"""Request and response models for transactions."""

import datetime as dt
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

_ID = Field(max_length=36)
_RECEIVED = Field(default=None, description="The size in the other account's currency.")
_FEE = Field(
    default=None,
    ge=0,
    description="Between currencies: minor units of the sending account, inside the amount sent.",
)
_RATE = Field(
    default=None,
    gt=0,
    description="What one unit sent buys. Give it instead of the other account's amount.",
)
_CURRENCY = Field(default=None, max_length=3, description="One of the account's currencies.")
_THEIRS = Field(default=None, max_length=3, description="The other account's currency.")
_AMOUNT = Field(description="Minor units. Money out is negative, money in is positive.")


class _TransactionCreate(BaseModel):
    account_id: str = _ID
    date: dt.date
    amount_minor: int = _AMOUNT
    description: str | None = Field(default=None, max_length=500)
    merchant: str | None = Field(default=None, max_length=60)
    category_id: str | None = Field(default=None, max_length=36)
    note: str | None = Field(default=None, max_length=500)
    transfer_account_id: str | None = Field(default=None, max_length=36)
    transfer_amount_minor: int | None = _RECEIVED
    transfer_fee_minor: int | None = _FEE
    transfer_rate: Decimal | None = _RATE
    currency: str | None = _CURRENCY
    transfer_currency: str | None = _THEIRS


class _TransactionUpdate(BaseModel):
    """Fields left out are not changed. Text sent as null is cleared."""

    date: dt.date | None = None
    amount_minor: int | None = None
    description: str | None = Field(default=None, max_length=500)
    merchant: str | None = Field(default=None, max_length=60)
    category_id: str | None = Field(default=None, max_length=36)
    note: str | None = Field(default=None, max_length=500)
    transfer_account_id: str | None = Field(default=None, max_length=36)
    transfer_amount_minor: int | None = _RECEIVED
    transfer_fee_minor: int | None = _FEE
    transfer_rate: Decimal | None = _RATE
    currency: str | None = _CURRENCY
    transfer_currency: str | None = _THEIRS


class _Transaction(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    account_id: str
    account_name: str
    date: dt.date
    description: str
    original_description: str | None
    amount_minor: int
    currency: str
    merchant: str | None
    category_id: str
    category_name: str
    note: str | None
    imported: bool
    editable: bool
    transfer_id: str | None
    transfer_account_id: str | None
    transfer_account_name: str | None
    transfer_amount_minor: int | None
    transfer_currency: str | None
    transfer_other_kept: bool
    transfer_received: bool
    transfer_fee_minor: int | None
    transfer_rate: Decimal | None
    fee_id: str | None
    fee_of_id: str | None
    has_statement: bool
    refund_of_id: str | None
    refund_of_name: str | None
    refund_of_date: dt.date | None
    refunded_minor: int
    reason: str | None
    needs_review: bool


class _CurrencyTotals(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    money_in_minor: int
    money_out_minor: int
    net_minor: int
    count: int


class _TransactionPage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[_Transaction]
    total_count: int
    totals: list[_CurrencyTotals]
    page: int
    page_size: int


class _CategorySpending(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    category_id: str
    category_name: str
    spent_minor: int


class _MerchantSpending(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    merchant: str
    spent_minor: int


class _MoneyFlow(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    key: str
    label: str
    money_in_minor: int
    money_out_minor: int


class _Transfer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    date: dt.date
    from_account_id: str
    from_account_name: str
    to_account_id: str
    to_account_name: str
    amount_minor: int
    currency: str


class _TransferTotal(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    currency: str
    amount_minor: int


class _TransferRoute(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    from_account_id: str
    from_account_name: str
    to_account_id: str
    to_account_name: str
    currency: str
    amount_minor: int
    count: int


class _TransferSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[_Transfer]
    totals: list[_TransferTotal]
    routes: list[_TransferRoute]


class _ImportedStatement(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    file_name: str
    imported_at: dt.datetime
    rows: int
    edited: int
    amount_minor: int
    currency: str
