"""Response bodies of the home page routes."""

from pydantic import BaseModel, ConfigDict, Field


class _StartStep(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    done: bool


class _GettingStarted(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    finished: bool
    steps: list[_StartStep]


class _TotalCurrencies(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    available: bool
    currencies: list[str]
    hidden: list[str]


class _HiddenCurrencies(BaseModel):
    model_config = ConfigDict(extra="forbid")

    currencies: list[str] = Field(max_length=50)
