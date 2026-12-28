"""Response bodies of the home page routes."""

from pydantic import BaseModel, ConfigDict


class _StartStep(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    done: bool


class _GettingStarted(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    finished: bool
    steps: list[_StartStep]
