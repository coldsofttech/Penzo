"""Request and response models for families and profiles.

Passwords and recovery keys are ``SecretStr`` so they cannot be printed by accident.
"""

from datetime import date, datetime

from penzo.profiles import ProfileType, TaxRegion
from pydantic import BaseModel, ConfigDict, Field, SecretStr

_NAME = Field(max_length=200, examples=["Smith"])
_SECRET = Field(max_length=2048)


class _Credentials(BaseModel):
    name: str = _NAME
    password: SecretStr = _SECRET


class _Recovery(BaseModel):
    name: str = _NAME
    recovery_key: SecretStr = _SECRET


class _Reset(_Recovery):
    new_password: SecretStr = _SECRET


class _PasswordChange(BaseModel):
    current_password: SecretStr = _SECRET
    new_password: SecretStr = _SECRET


class _Password(BaseModel):
    password: SecretStr = _SECRET


class _RecoveryKey(BaseModel):
    recovery_key: str


class _Valid(BaseModel):
    valid: bool


class _Region(BaseModel):
    tax_region: TaxRegion


class _Family(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    is_primary: bool


class _Created(BaseModel):
    family: _Family
    recovery_key: str = Field(description="Shown once. It cannot be read again.")


class _Session(BaseModel):
    family: _Family
    read_only: bool
    tax_region: TaxRegion


class _Unlocked(_Session):
    token: str = Field(description="Send it as 'Authorization: Bearer <token>'.")


class _ProfileCreate(BaseModel):
    name: str = Field(max_length=200, examples=["Asha"])
    type: ProfileType
    date_of_birth: date | None = None
    tax_region: TaxRegion | None = None
    avatar: str = Field(default="fox", max_length=20)


class _ProfileUpdate(BaseModel):
    """Fields left out are not changed. A null date of birth clears it."""

    name: str | None = Field(default=None, max_length=200)
    avatar: str | None = Field(default=None, max_length=20)
    tax_region: TaxRegion | None = None
    date_of_birth: date | None = None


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


class _Age(BaseModel):
    age: int | None
