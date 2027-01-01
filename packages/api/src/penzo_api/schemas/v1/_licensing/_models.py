"""Request and response bodies of the licence routes."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr


class _LicenseKey(BaseModel):
    key: SecretStr = Field(min_length=1, max_length=64 * 1024)


class _LicenseTypeChoice(BaseModel):
    type: Literal["trial", "pro"]


class _Feature(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    unlocked: bool


class _License(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    addons_installed: bool
    active: bool
    type: str | None
    status: str | None
    detail: str
    expires: datetime | None
    features: list[_Feature]
    days_left: int | None
    notice: int | None


class _PlanCount(BaseModel):
    free: int
    pro: int | None


class _Plans(BaseModel):
    limits: dict[str, Any]
    content: dict[str, _PlanCount]


class _PlanUsage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    used: int
    limit: int | None


class _LicenseRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    type: str
    device_id: str
    email: str
    subject: str
    message: str
