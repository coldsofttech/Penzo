"""Request and response models for signing in and recovery.

Passwords and recovery keys are ``SecretStr`` so they cannot be printed by accident.
"""

from datetime import date

from penzo.money import Currency
from penzo.profiles import TaxRegion
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from penzo_api.schemas.v1._families._models import _Family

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


class _Session(BaseModel):
    family: _Family
    read_only: bool
    tax_region: TaxRegion
    main_currency: Currency
    family_transfers: bool
    month_start_day: int
    week_start_day: int
    profile_id: str
    is_admin: bool
    must_change_password: bool


class _LoggedIn(_Session):
    token: str = Field(description="Send it as 'Authorization: Bearer <token>'.")


class WhoAmIResponse(BaseModel):
    subject: str = Field(description="Identity of the caller.")
    method: str = Field(description="How the caller was authenticated.")
