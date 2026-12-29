"""Request and response models for families and profiles.

Passwords and recovery keys are ``SecretStr`` so they cannot be printed by accident.
"""

from datetime import date, datetime

from penzo.money import Currency
from penzo.profiles import ProfileType, TaxRegion
from pydantic import BaseModel, ConfigDict, Field, SecretStr

_NAME = Field(max_length=200, examples=["Smith"])
_SECRET = Field(max_length=2048)


class _Credentials(BaseModel):
    name: str = _NAME
    password: SecretStr = _SECRET


class _NewFamily(_Credentials):
    admin_name: str = Field(max_length=200, examples=["Asha"])
    date_of_birth: date = Field(description="The admin's. They must be 18 or over.")


class _SignIn(_Credentials):
    profile_id: str | None = Field(
        default=None, max_length=36, description="Leave out to sign in as the admin."
    )


class _SignInProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    avatar: str
    is_admin: bool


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


class _MainCurrency(BaseModel):
    main_currency: Currency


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


class _Session(BaseModel):
    family: _Family
    read_only: bool
    tax_region: TaxRegion
    main_currency: Currency
    family_transfers: bool
    profile_id: str
    is_admin: bool
    must_change_password: bool


class _LoggedIn(_Session):
    token: str = Field(description="Send it as 'Authorization: Bearer <token>'.")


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


class _FamilyRoom(BaseModel):
    can_add: bool


class _ProfileRoom(BaseModel):
    adult: bool
    junior: bool


class _ProfileAdded(_Profile, _TemporaryPassword):
    pass


class _Age(BaseModel):
    age: int | None
