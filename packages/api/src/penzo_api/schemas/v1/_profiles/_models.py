"""Request and response models for profiles."""

from datetime import date, datetime

from penzo.profiles import ProfileType, TaxRegion
from pydantic import BaseModel, Field


class _ProfileCreate(BaseModel):
    name: str = Field(max_length=200, examples=["Asha"])
    type: ProfileType
    date_of_birth: date
    tax_region: TaxRegion | None = None
    avatar: str = Field(default="star", max_length=20)


class _ProfileUpdate(BaseModel):
    """Fields left out are not changed. A date of birth cannot be cleared."""

    name: str | None = Field(default=None, max_length=200)
    avatar: str | None = Field(default=None, max_length=20)
    tax_region: TaxRegion | None = None
    date_of_birth: date | None = None
    become_adult: bool = False


class _Profile(BaseModel):
    id: str
    name: str
    type: ProfileType
    avatar: str
    tax_region: TaxRegion
    date_of_birth: date | None
    created_at: datetime
    archived_at: datetime | None
    read_only: bool


class _TemporaryPassword(BaseModel):
    temporary_password: str = Field(description="Shown once. The member replaces it.")


class _ProfileRoom(BaseModel):
    adult: bool
    junior: bool


class _ProfileAdded(_Profile, _TemporaryPassword):
    pass


class _ProfileRestored(_Profile):
    temporary_password: str | None = Field(
        description="Shown once. The member replaces it. Empty if the profile was not archived."
    )


class _Age(BaseModel):
    age: int | None
