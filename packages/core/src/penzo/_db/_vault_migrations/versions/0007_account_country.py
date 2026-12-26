"""Each account has a country. Existing accounts take their profile's tax region.

Revision ID: 0007
Revises: 0006
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    column = sa.Column("country", sa.String(2), nullable=False, server_default="GB")
    op.add_column("account", column)
    op.execute(
        "UPDATE account SET country = "
        "(SELECT CASE tax_region WHEN 'UK' THEN 'GB' ELSE tax_region END "
        "FROM profile WHERE profile.id = account.profile_id)"
    )
    # Institutions used tax regions; both now use ISO country codes.
    op.execute("UPDATE institution SET country = 'GB' WHERE country = 'UK'")


def downgrade() -> None:
    op.drop_column("account", "country")
