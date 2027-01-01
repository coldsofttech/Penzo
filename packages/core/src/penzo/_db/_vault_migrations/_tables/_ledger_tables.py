"""Accounts, imports and transactions in a family's encrypted database."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, Index, String, false
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase
from penzo._db._types import _UtcDateTime

__all__: list[str] = []


class _Record:
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(_UtcDateTime())
    deleted_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)


class _AccountRow(_Record, _VaultBase):
    __tablename__ = "account"

    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.id"), index=True)
    name: Mapped[str] = mapped_column(String(60))
    institution: Mapped[str | None] = mapped_column(String(60), default=None)
    type: Mapped[str] = mapped_column(String(11))
    currency: Mapped[str] = mapped_column(String(3))
    country: Mapped[str] = mapped_column(String(2))
    closed_at: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    held_since: Mapped[datetime | None] = mapped_column(_UtcDateTime(), default=None)
    account_number: Mapped[str | None] = mapped_column(String(34), default=None)
    sort_code: Mapped[str | None] = mapped_column(String(6), default=None)
    ifsc: Mapped[str | None] = mapped_column(String(11), default=None)
    routing_number: Mapped[str | None] = mapped_column(String(9), default=None)
    card_ending: Mapped[str | None] = mapped_column(String(5), default=None)
    email: Mapped[str | None] = mapped_column(String(254), default=None)
    opening_minor: Mapped[int | None] = mapped_column(BigInteger(), default=None)
    opening_date: Mapped[date | None] = mapped_column(Date(), default=None)


class _ImportBatchRow(_Record, _VaultBase):
    __tablename__ = "import_batch"

    account_id: Mapped[str] = mapped_column(ForeignKey("account.id"), index=True)


class _StatementRow(_Record, _VaultBase):
    __tablename__ = "statement"

    account_id: Mapped[str] = mapped_column(ForeignKey("account.id"), index=True)
    import_batch_id: Mapped[str] = mapped_column(ForeignKey("import_batch.id"), index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    file_sha256: Mapped[str] = mapped_column(String(64))
    original_ref: Mapped[str | None] = mapped_column(String(255), default=None)
    period_start: Mapped[date | None] = mapped_column(Date(), default=None)
    period_end: Mapped[date | None] = mapped_column(Date(), default=None)


class _TxnRow(_Record, _VaultBase):
    """A money movement. Its source values are locked once it belongs to a statement."""

    __tablename__ = "txn"

    account_id: Mapped[str] = mapped_column(ForeignKey("account.id"))
    statement_id: Mapped[str | None] = mapped_column(
        ForeignKey("statement.id"), index=True, default=None
    )
    date: Mapped[date] = mapped_column(Date())
    description: Mapped[str | None] = mapped_column(String(500), default=None)
    amount_minor: Mapped[int] = mapped_column(BigInteger())
    currency: Mapped[str] = mapped_column(String(3))
    # The bank's wording, kept only while an imported description is overridden.
    original_description: Mapped[str | None] = mapped_column(String(500), default=None)

    @property
    def _bank_description(self) -> str | None:
        """The description as the statement had it, whatever is shown now."""
        if self.original_description is None:
            return self.description
        return self.original_description

    def _override_description(self, text: str | None) -> None:
        """Show other wording, keeping the bank's. Giving the bank's back ends that."""
        original = self._bank_description or ""
        self.original_description = None if (text or "") == original else original
        self.description = text

    def _wording(self) -> dict[str, str | None]:
        """Both descriptions, to copy onto a transfer's other side."""
        return {
            "description": self.description,
            "original_description": self.original_description,
        }

    __table_args__ = (
        Index("ix_txn_account_id_date", "account_id", "date"),
        Index("ix_txn_date_id", "date", "id"),
    )
    merchant: Mapped[str | None] = mapped_column(String(60), default=None)
    # The bank's own ID for the transaction, when the statement has one.
    external_id: Mapped[str | None] = mapped_column(String(100), default=None)
    # Shared by the two sides of a transfer between accounts.
    transfer_id: Mapped[str | None] = mapped_column(String(36), index=True, default=None)
    # The side another profile sent: only its note and category can be changed here.
    transfer_received: Mapped[bool] = mapped_column(Boolean(), default=False)
    # Set on a transfer's fee entry: the sending side it belongs to.
    fee_of_id: Mapped[str | None] = mapped_column(String(36), index=True, default=None)


class _TxnLineRow(_VaultBase):
    """How a transaction's amount is divided. There is one line until splits arrive."""

    __tablename__ = "txn_line"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    txn_id: Mapped[str] = mapped_column(ForeignKey("txn.id"), index=True)
    amount_minor: Mapped[int] = mapped_column(BigInteger())
    currency: Mapped[str] = mapped_column(String(3))
    note: Mapped[str | None] = mapped_column(String(500), default=None)
    category_id: Mapped[str | None] = mapped_column(String(36), index=True, default=None)
    # Why the category was chosen, whether a person chose it, and whether to check it.
    reason: Mapped[str | None] = mapped_column(String(200), default=None)
    chosen: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
    needs_review: Mapped[bool] = mapped_column(Boolean(), default=False, server_default=false())
