"""The category, merchant and rule tables."""

from __future__ import annotations

from typing import Any

from sqlalchemy import JSON, String, UniqueConstraint, false, true
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._vault_migrations._tables._ledger_tables import _Record

__all__: list[str] = []


class _Shareable(_Record):
    """A row the whole family uses once ``owner_id`` is empty.

    Until then only the profile that added it does. ``dismissed`` means the admin chose
    to leave it that way.
    """

    owner_id: Mapped[str | None] = mapped_column(String(36), default=None, index=True)
    dismissed: Mapped[bool] = mapped_column(default=False)


class _CategoryRow(_Shareable, _VaultBase):
    __tablename__ = "category"

    name: Mapped[str] = mapped_column(String(60))
    type: Mapped[str] = mapped_column(String(8))
    parent_id: Mapped[str | None] = mapped_column(String(36), default=None, index=True)
    key: Mapped[str | None] = mapped_column(String(80), default=None, unique=True)
    system: Mapped[bool] = mapped_column(default=False)
    icon: Mapped[str] = mapped_column(String(64), default="tag")
    position: Mapped[int] = mapped_column(default=10_000)


class _MerchantRow(_Shareable, _VaultBase):
    __tablename__ = "merchant"

    name: Mapped[str] = mapped_column(String(60))
    category_id: Mapped[str | None] = mapped_column(String(36), default=None)
    type: Mapped[str | None] = mapped_column(String(20), default=None)
    system: Mapped[bool] = mapped_column(default=False, server_default=false())
    region: Mapped[str | None] = mapped_column(String(10), default=None)
    # Words the family added. Those shipped are not stored.
    keywords: Mapped[list[str] | None] = mapped_column(JSON, default=None)


class _LearnedRow(_Record, _VaultBase):
    """The category the family last chose for a name, by which way the money went."""

    __tablename__ = "category_learned"
    __table_args__ = (UniqueConstraint("direction", "name"),)

    direction: Mapped[str] = mapped_column(String(3))
    name: Mapped[str] = mapped_column(String(100))
    category_id: Mapped[str] = mapped_column(String(36))
    # How many times running this category was chosen.
    hits: Mapped[int] = mapped_column(default=1, server_default="1")
    merchant: Mapped[str | None] = mapped_column(String(60), default=None)


class _RuleRow(_Shareable, _VaultBase):
    __tablename__ = "category_rule"

    category_id: Mapped[str] = mapped_column(String(36), index=True)
    merchant: Mapped[str | None] = mapped_column(String(60), default=None)
    text: Mapped[str | None] = mapped_column(String(100), default=None)
    min_amount: Mapped[str | None] = mapped_column(String(24), default=None)
    max_amount: Mapped[str | None] = mapped_column(String(24), default=None)
    account_id: Mapped[str | None] = mapped_column(String(36), default=None)
    # Further conditions and actions, which a licensed add-on reads.
    conditions: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=None)
    actions: Mapped[dict[str, Any] | None] = mapped_column(JSON, default=None)
    enabled: Mapped[bool] = mapped_column(default=True, server_default=true())
    position: Mapped[int | None] = mapped_column(default=None)
