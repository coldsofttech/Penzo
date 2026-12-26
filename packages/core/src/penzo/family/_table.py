from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, Index, LargeBinary, String, false, text
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _Base
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _FamilyRow(_Base):
    """The stored form of a family, including its wrapped data key, never exposed publicly."""

    __tablename__ = "family"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(60))
    name_key: Mapped[str] = mapped_column(String(240))
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    deleted_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    is_primary: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
    kdf_salt: Mapped[bytes] = mapped_column(LargeBinary())
    kdf_time: Mapped[int]
    kdf_memory_kib: Mapped[int]
    kdf_lanes: Mapped[int]
    password_wrap: Mapped[bytes] = mapped_column(LargeBinary())
    recovery_salt: Mapped[bytes] = mapped_column(LargeBinary())
    recovery_wrap: Mapped[bytes] = mapped_column(LargeBinary())
    failed_attempts: Mapped[int] = mapped_column(default=0, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)

    __table_args__ = (
        Index(
            "family_name_key_active",
            "name_key",
            unique=True,
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )
