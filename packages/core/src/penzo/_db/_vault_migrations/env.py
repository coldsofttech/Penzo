"""Alembic environment for a family's encrypted database."""

from alembic import context

# Importing the table modules registers every table on the metadata.
import penzo._db._vault_migrations._tables._category_tables
import penzo._db._vault_migrations._tables._ledger_tables
import penzo._db._vault_migrations._tables._vault_tables
import penzo.importers._table
import penzo.institutions._table
import penzo.notifications._table
import penzo.profiles._table  # noqa: F401
from penzo._db._base import _VaultBase

connection = context.config.attributes.get("connection")
if connection is None:
    raise RuntimeError("Migrations must be run through penzo.client().")

context.configure(
    connection=connection,
    target_metadata=_VaultBase.metadata,
    render_as_batch=True,
    compare_type=True,
)

if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not supported.")

with context.begin_transaction():
    context.run_migrations()
