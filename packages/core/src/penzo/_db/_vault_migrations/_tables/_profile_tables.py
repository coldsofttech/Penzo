from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _ProfileRow(_VaultBase):
    """The stored form of a profile, inside the family's encrypted database."""

    __tablename__ = "profile"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(60))
    name_key: Mapped[str] = mapped_column(String(240))
    type: Mapped[str] = mapped_column(String(6))
    avatar: Mapped[str] = mapped_column(String(20))
    tax_region: Mapped[str] = mapped_column(String(2))
    date_of_birth: Mapped[date | None] = mapped_column(Date(), default=None)
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    # When the profile took its current type; decides who keeps a slot when the plan limit drops.
    type_since: Mapped[datetime] = mapped_column(_UtcDateTime())
    archived_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)

    __table_args__ = (
        Index(
            "profile_name_key_active",
            "name_key",
            unique=True,
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )
