"""Request and response bodies of the feed routes."""

from pydantic import BaseModel, ConfigDict, StrictBool


class _FeedProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    country: str


class _Feed(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    configured: bool
    auto_check: bool
    profiles: list[_FeedProfile]
    release_version: str | None
    release_url: str | None


class _FeedSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    auto_check: StrictBool
