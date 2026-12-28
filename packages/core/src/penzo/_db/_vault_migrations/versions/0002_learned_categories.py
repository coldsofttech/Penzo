"""Remember the categories the family chooses.

Revision ID: 0002
Revises: 0001
"""

from __future__ import annotations

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the table of learned categories."""
    from alembic import op

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow

    _LearnedRow.metadata.tables[_LearnedRow.__tablename__].create(op.get_bind())


def downgrade() -> None:
    """Drop the table of learned categories."""
    from alembic import op

    op.drop_table("category_learned")
