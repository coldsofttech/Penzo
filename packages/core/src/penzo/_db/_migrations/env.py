"""Alembic environment configuration for online database migrations."""

from alembic import context

import penzo.family._sign_in._table
import penzo.family._table  # noqa: F401
from penzo._db._base import _Base

connection = context.config.attributes.get("connection")
if connection is None:
    raise RuntimeError("Migrations must be run through penzo.client().")

context.configure(
    connection=connection,
    target_metadata=_Base.metadata,
    render_as_batch=True,
    compare_type=True,
)

if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not supported.")

with context.begin_transaction():
    context.run_migrations()
