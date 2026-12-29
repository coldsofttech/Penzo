"""Request and response models for families."""

from penzo.money import Currency
from penzo.profiles import TaxRegion
from pydantic import BaseModel, ConfigDict, Field


class _Region(BaseModel):
    tax_region: TaxRegion


class _MainCurrency(BaseModel):
    main_currency: Currency


class _MonthStartDay(BaseModel):
    month_start_day: int = Field(ge=1, le=28)


class _WeekStartDay(BaseModel):
    week_start_day: int = Field(ge=0, le=6, description="0 is Monday, 6 is Sunday.")


class _FamilyTransfers(BaseModel):
    enabled: bool


class _Family(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    is_primary: bool


class _Created(BaseModel):
    family: _Family
    recovery_key: str = Field(description="Shown once. It cannot be read again.")


class _FamilyRoom(BaseModel):
    can_add: bool
