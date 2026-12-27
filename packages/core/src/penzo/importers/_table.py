from __future__ import annotations

from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _FormatRow(_VaultBase):
    """A saved column mapping, shared by the family. It may be for one bank or account type."""

    __tablename__ = "statement_format"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    deleted_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    # Not a foreign key: a format outlives the profile that made it.
    created_by: Mapped[str] = mapped_column(String(36))
    institution: Mapped[str | None] = mapped_column(String(60), default=None, index=True)
    name: Mapped[str] = mapped_column(String(60))
    # JSON: the file's headings, and which of them holds what.
    columns: Mapped[str] = mapped_column(Text())
    mapping: Mapped[str] = mapped_column(Text())
    account_type: Mapped[str | None] = mapped_column(String(11), default=None)
    # The kind of file it reads: csv or pdf.
    file_type: Mapped[str] = mapped_column(String(5), server_default="csv")
    # When its columns were last saved.
    updated_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
