"""Request and response models for institutions."""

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


class _InstitutionSplit(BaseModel):
    into: tuple[str, str] = Field(examples=[["Lloyds", "Halifax"]])
    default: str = Field(max_length=200)


class _Institution(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str | None
    name: str
    kind: InstitutionKind
    country: Country | None
    custom: bool
