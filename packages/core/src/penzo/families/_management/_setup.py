"""Fill a new family's database with its admin profile."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

__all__: list[str] = []

_ADMIN_KEY = "admin_profile_id"


def _create_vault(path: Path, data_key: bytearray, admin: _ProfileRow) -> None:
    """Create the encrypted database holding the admin profile."""
    from sqlalchemy.orm import sessionmaker

    from penzo._db._vault import _open_vault
    from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

    engine = _open_vault(path, data_key, create=True)
    try:
        with sessionmaker(engine, expire_on_commit=False).begin() as session:
            session.add(admin)
            session.add(_MetaRow(key=_ADMIN_KEY, value=admin.id))
    finally:
        engine.dispose()
