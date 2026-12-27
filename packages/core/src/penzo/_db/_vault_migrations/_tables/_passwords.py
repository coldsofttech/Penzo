"""Remembered statement passwords. The vault they are in is encrypted."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.orm import Mapped, mapped_column

from penzo._db._base import _VaultBase

__all__: list[str] = []


class _PasswordRow(_VaultBase):
    """The password that opens an account's PDF statements. Kept apart from the account so it
    is never read with it.
    """

    __tablename__ = "statement_password"

    account_id: Mapped[str] = mapped_column(sa.ForeignKey("account.id"), primary_key=True)
    password: Mapped[str] = mapped_column(sa.Text())


def _create() -> None:
    op.create_table(
        "statement_password",
        sa.Column("account_id", sa.String(36), sa.ForeignKey("account.id"), primary_key=True),
        sa.Column("password", sa.Text(), nullable=False),
    )


def _drop() -> None:
    op.drop_table("statement_password")
