"""Links between transactions: refunds, confirmed pairs and dismissed suggestions."""

from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase

__all__: list[str] = []


class _RefundRow(_VaultBase):
    """Money back, linked to the one payment it returns."""

    __tablename__ = "txn_refund"

    refund_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    payment_id: Mapped[str] = mapped_column(String(36), index=True)
    # The refund's category before linking, given back when it is unlinked.
    category_id: Mapped[str | None] = mapped_column(String(36), default=None)


class _PairedRow(_VaultBase):
    """A transfer made by confirming two existing entries, so neither is ever deleted for it."""

    __tablename__ = "transfer_paired"

    transfer_id: Mapped[str] = mapped_column(String(36), primary_key=True)


class _DismissedRow(_VaultBase):
    """A suggested pair the profile turned down."""

    __tablename__ = "transfer_dismissed"

    out_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    in_id: Mapped[str] = mapped_column(String(36), primary_key=True)
