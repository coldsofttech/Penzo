"""Request and response models for institutions."""

from datetime import datetime

from penzo.countries import Country
from penzo.institutions import InstitutionKind
from pydantic import BaseModel, ConfigDict, Field


class _InstitutionCreate(BaseModel):
    name: str = Field(max_length=200, examples=["My Credit Union"])
    kind: InstitutionKind
    country: Country | None = None


class _InstitutionUpdate(BaseModel):
    """Fields left out are not changed. A country sent as null is cleared."""

    name: str | None = Field(default=None, max_length=200)
    kind: InstitutionKind | None = None
    country: Country | None = None


class _Institution(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str | None
    name: str
    kind: InstitutionKind
    country: Country | None
    countries: list[Country]
    custom: bool
    shared: bool


class _InstitutionPlan(BaseModel):
    custom_limit: int | None


class _PendingInstitution(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    countries: list[Country]
    profiles: list[str]
    added_at: datetime
    own_profile: str | None


class _PendingName(BaseModel):
    pending: str = Field(max_length=200, examples=["My Credit Union"])


class _PendingApproval(_PendingName, _InstitutionCreate):
    """``pending`` is the typed name; ``name`` is what to list it as."""


class _PendingMerge(_PendingName):
    into: str = Field(max_length=200, examples=["Monzo"])
