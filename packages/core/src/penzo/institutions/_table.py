from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._vault_migrations._tables._ledger_tables import _Record

__all__: list[str] = []


class _InstitutionRow(_Record, _VaultBase):
    __tablename__ = "institution"

    name: Mapped[str] = mapped_column(String(60))
    kind: Mapped[str] = mapped_column(String(20))
    country: Mapped[str | None] = mapped_column(String(2), default=None)


class _DismissedNameRow(_VaultBase):
    """A typed name the admin chose not to add, so it is not offered again."""

    __tablename__ = "dismissed_institution"

    name_key: Mapped[str] = mapped_column(String(240), primary_key=True)
