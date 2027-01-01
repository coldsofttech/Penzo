"""Response body of the diagnostics route."""

from pydantic import BaseModel, ConfigDict


class _Diagnostics(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    text: str
