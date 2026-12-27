"""Saved statement formats."""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from penzo._db._types import _UtcDateTime


def _create() -> None:
    op.create_table(
        "statement_format",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("created_at", _UtcDateTime(), nullable=False),
        sa.Column("deleted_at", _UtcDateTime(), nullable=True),
        sa.Column("created_by", sa.String(36), nullable=False),
        sa.Column("institution", sa.String(60), nullable=True),
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("columns", sa.Text(), nullable=False),
        sa.Column("mapping", sa.Text(), nullable=False),
        sa.Column("account_type", sa.String(11), nullable=True),
        sa.Column("file_type", sa.String(5), nullable=False, server_default="csv"),
        sa.Column("updated_at", _UtcDateTime(), nullable=True),
    )
    op.create_index("ix_statement_format_institution", "statement_format", ["institution"])


def _drop() -> None:
    op.drop_table("statement_format")
