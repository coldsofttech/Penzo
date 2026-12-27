from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._types import _UtcDateTime
from penzo._db._vault_migrations._tables._ledger_tables import _Record

__all__: list[str] = []


class _NotificationRow(_Record, _VaultBase):
    __tablename__ = "notification"

    recipient_id: Mapped[str] = mapped_column(ForeignKey("profile.id"), index=True)
    kind: Mapped[str] = mapped_column(String(30))
    subject_key: Mapped[str] = mapped_column(String(240))
    title: Mapped[str] = mapped_column(String(200))
    text: Mapped[str] = mapped_column(String(500))
    read_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    resolved_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    outcome: Mapped[str | None] = mapped_column(String(200), default=None)
