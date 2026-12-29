"""The other currencies of an account, and what add-ons keep for a family."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _AccountCurrencyRow(_VaultBase):
    """A currency an account holds besides its main one."""

    __tablename__ = "account_currency"

    account_id: Mapped[str] = mapped_column(ForeignKey("account.id"), primary_key=True)
    currency: Mapped[str] = mapped_column(String(3), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    opening_minor: Mapped[int | None] = mapped_column(BigInteger(), default=None)
    opening_date: Mapped[date | None] = mapped_column(Date(), default=None)


class _AddonDataRow(_VaultBase):
    """One JSON value an add-on keeps in the family's encrypted database."""

    __tablename__ = "addon_data"

    addon: Mapped[str] = mapped_column(String(40), primary_key=True)
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(Text())
