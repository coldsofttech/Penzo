"""The category for money sent to or received from someone outside the family's accounts.

Revision ID: 0005
Revises: 0004
"""

from __future__ import annotations

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add the category."""
    from alembic import op

    from penzo.categories._seed import _add_shipped

    _add_shipped(op.get_bind(), "transfers.with_others")


def downgrade() -> None:
    """Keep the category, as transactions may use it."""
