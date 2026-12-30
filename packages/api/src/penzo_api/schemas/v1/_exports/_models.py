"""Request and response models for exports."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class _ExportFile(BaseModel):
    file_name: str
    media_type: str
    data: str = Field(description="The file's content, in base64.")


class _TransactionExport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filters: dict[str, Any] = Field(
        default_factory=dict,
        max_length=20,
        description="The filters of the transaction list, by their query names.",
    )
    columns: list[str] = Field(default_factory=list, max_length=20)
    sort: str = Field(default="date", max_length=20)
    descending: bool = True
    everyone: bool = Field(default=False, description="The admin only: every profile's.")
