from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase

__all__: list[str] = []


class _MetaRow(_VaultBase):
    """A named value about the family database itself."""

    __tablename__ = "meta"

    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[str] = mapped_column(String(200))
