"""Request and response models for accounts."""

from datetime import date, datetime
from datetime import date as _Date

from penzo.accounts import AccountType
from penzo.countries import Country
from pydantic import BaseModel, ConfigDict, Field

_TEXT = Field(default=None, max_length=200)
# Long enough for any email address, the longest number an account holds.
_NUMBER = Field(default=None, max_length=300)


class _Numbers(BaseModel):
    """The numbers that match statements to an account. Which apply depends on type and country."""

    account_number: str | None = _NUMBER
    sort_code: str | None = _NUMBER
    ifsc: str | None = _NUMBER
    routing_number: str | None = _NUMBER
    card_ending: str | None = _NUMBER
    email: str | None = _NUMBER


class _AccountCreate(_Numbers):
    name: str = Field(max_length=200, examples=["Everyday"])
    type: AccountType
    currency: str = Field(max_length=3, examples=["GBP"])
    institution: str | None = _TEXT
    country: Country | None = None
    opening_balance_minor: int | None = None
    opening_date: date | None = None


class _AccountUpdate(_Numbers):
    """Fields left out are not changed. A number sent as null is cleared, as is the institution of
    a cash or other account."""

    name: str | None = _TEXT
    institution: str | None = _TEXT
    type: AccountType | None = None
    currency: str | None = Field(default=None, max_length=3)
    country: Country | None = None
    opening_balance_minor: int | None = None
    opening_date: date | None = None


class _TransferTarget(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    type: AccountType
    currency: str
    owner_name: str


class _CurrencyBalance(BaseModel):
    """What an account holds in one of its other currencies."""

    model_config = ConfigDict(from_attributes=True)

    currency: str
    opening_balance_minor: int | None
    opening_date: date | None
    balance_minor: int | None
    balance_date: date | None
    net_minor: int | None
    net_date: date | None


class _OtherCurrency(BaseModel):
    currency: str = Field(max_length=3, examples=["INR"])
    opening_balance_minor: int | None = None
    opening_date: date | None = None


class _OtherCurrencies(BaseModel):
    currencies: list[_OtherCurrency] = Field(max_length=20)


class _Account(_Numbers):
    model_config = ConfigDict(from_attributes=True)

    id: str
    profile_id: str
    name: str
    institution: str | None
    type: AccountType
    currency: str
    country: Country
    created_at: datetime
    closed_at: datetime | None
    read_only: bool
    opening_balance_minor: int | None
    opening_date: date | None
    balance_minor: int | None
    balance_date: date | None
    net_minor: int | None
    net_date: date | None
    other_currencies: list[_CurrencyBalance]


class _AccountContents(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    statements: int
    transactions: int


class _Statement(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    file_name: str
    imported_at: datetime
    period_start: _Date | None
    period_end: _Date | None
    transactions: int
    transaction_id: str
    has_file: bool


class _AccountCount(BaseModel):
    accounts: int


class _BalancePoint(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date: _Date
    balance_minor: int


class _BalanceTrend(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_id: str
    currency: str
    points: list[_BalancePoint]
