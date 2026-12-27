"""Request and response models for statement import."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

# The API's 1 MB body limit is reached at about this much base64 text.
_CONTENT = Field(min_length=1, max_length=1_000_000, description="The file, base64 encoded.")
_COLUMN = Field(default=None, max_length=500)


class _Mapping(BaseModel):
    """Which column holds what. Give ``amount``, or ``debit`` and ``credit``."""

    model_config = ConfigDict(from_attributes=True)

    date: str = Field(max_length=500)
    description: str = Field(max_length=500)
    amount: str | None = _COLUMN
    debit: str | None = _COLUMN
    credit: str | None = _COLUMN
    balance: str | None = _COLUMN
    date_format: str | None = Field(default=None, max_length=30)
    decimal: str | None = Field(default=None, max_length=1)
    invert: bool = False
    transaction_id: str | None = _COLUMN
    flag: str | None = _COLUMN
    credit_values: list[Annotated[str, Field(max_length=30)]] = Field(
        default_factory=list, max_length=10
    )
    fill_dates: bool = False


class _File(BaseModel):
    content: str = _CONTENT


class _Read(_File):
    account_id: str = Field(max_length=36)
    file_name: str = Field(min_length=1, max_length=255)
    mapping: _Mapping | None = None


class _Row(BaseModel):
    """Money out is negative, in the currency's minor units."""

    model_config = ConfigDict(from_attributes=True)

    date: date | None
    description: str = Field(max_length=500)
    amount_minor: int | None
    balance_minor: int | None = None
    line: int | None = None
    problem: str | None = Field(default=None, max_length=200)
    duplicate: bool = False
    include: bool = True
    external_id: str | None = Field(default=None, max_length=100)
    blocked: bool = False


class _Staged(BaseModel):
    """A statement for review. ``mapping`` is null when the columns have to be chosen."""

    mapping: _Mapping | None = None
    columns: list[str]
    sample: list[list[str]] = []
    rows: list[_Row] = []
    currency: str = ""
    exponent: int = 2
    symbol: str = ""
    decimal_separator: str = "."
    thousands_separator: str = ","
    file_name: str = ""
    file_sha256: str = ""


class _Commit(BaseModel):
    account_id: str = Field(max_length=36)
    file_name: str = Field(min_length=1, max_length=255)
    file_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    rows: list[_Row] = Field(max_length=20_000)


class _Summary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rows_read: int
    needing_attention: int
    duplicates: int
    saved: int


class _JobStatus(BaseModel):
    """A background import. ``total`` is 0 until the number of rows to save is known."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    state: Literal["running", "done", "failed", "cancelled"]
    done: int
    total: int
    result: _Staged | _Summary | None = None
    error: str | None = None


class _Suggestion(BaseModel):
    account_id: str | None


class _FormatSave(BaseModel):
    account_id: str = Field(max_length=36)
    name: str = Field(min_length=1, max_length=60)
    columns: list[str] = Field(min_length=1, max_length=100)
    mapping: _Mapping
    institution: str | None = Field(default=None, max_length=60)
    account_type: str | None = Field(default=None, max_length=11)


class _Format(BaseModel):
    """A saved column mapping. ``editable`` says whether you can change or delete it."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    institution: str | None
    account_type: str | None
    columns: list[str]
    mapping: _Mapping
    editable: bool
    file_type: str


class _Formats(BaseModel):
    can_save: bool
    formats: list[_Format]


class _FormatName(BaseModel):
    name: str = Field(min_length=1, max_length=60)
