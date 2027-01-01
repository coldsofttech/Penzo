"""The log settings of this installation."""

from penzo.logs import LogMode
from pydantic import BaseModel, ConfigDict, Field, StrictInt


class _LogSettings(BaseModel):
    """How much is logged, and how long the files are kept."""

    model_config = ConfigDict(from_attributes=True, extra="forbid")

    mode: LogMode
    keep_days: StrictInt = Field(ge=1, le=365)
    max_mb: StrictInt = Field(ge=1, le=1000)
