"""The ledger tables: upgrading an older database and locking imported values."""

# The SQL below is built from this module's own constants, never from input.
# ruff: noqa: S608

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

import penzo._db
import penzo._db._ledger_tables
import penzo.family.profiles._table
from penzo._db._base import _VaultBase
from penzo._db._migrate import _upgrade

if TYPE_CHECKING:
    from collections.abc import Iterator

    from sqlalchemy import Engine

_NOW = "2026-01-01T00:00:00+00:00"


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    """A database made by the previous version, then upgraded."""
    engine = create_engine(f"sqlite:///{tmp_path / 'vault.db'}")
    config = Config()
    scripts = Path(penzo._db.__file__).parent / "_vault_migrations"
    config.set_main_option("script_location", str(scripts))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "0001")
        connection.execute(
            text(
                "INSERT INTO profile (id, name, name_key, type, avatar, tax_region,"
                f" created_at, type_since) VALUES ('p', 'A', 'a', 'adult', 'bug', 'UK',"
                f" '{_NOW}', '{_NOW}')"
            )
        )
    _upgrade(engine, "_vault_migrations")
    with engine.begin() as connection:
        for statement in (
            "INSERT INTO account (id, created_at, profile_id, name, type, currency)"
            f" VALUES ('a', '{_NOW}', 'p', 'Main', 'current', 'GBP')",
            f"INSERT INTO import_batch (id, created_at, account_id) VALUES ('b', '{_NOW}', 'a')",
            "INSERT INTO statement (id, created_at, account_id, import_batch_id, file_name,"
            f" file_sha256) VALUES ('s', '{_NOW}', 'a', 'b', 'jan.csv', 'x')",
            "INSERT INTO txn (id, created_at, account_id, statement_id, date, description,"
            f" amount_minor, currency) VALUES ('imported', '{_NOW}', 'a', 's', '2026-01-01',"
            " 'SHOP', -100, 'GBP'),"
            f" ('manual', '{_NOW}', 'a', NULL, '2026-01-01', NULL, -100, 'GBP')",
        ):
            connection.execute(text(statement))
    yield engine
    engine.dispose()


def _set(engine: Engine, txn: str, column: str, value: object) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(f"UPDATE txn SET {column} = :value WHERE id = :id"), {"value": value, "id": txn}
        )


def test_upgrade_keeps_data_and_matches_the_models(engine: Engine) -> None:
    with engine.connect() as connection:
        assert connection.execute(text("SELECT name FROM profile")).scalar_one() == "A"
        assert compare_metadata(MigrationContext.configure(connection), _VaultBase.metadata) == []


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("date", date(2026, 2, 1).isoformat()),
        ("description", "OTHER"),
        ("amount_minor", -200),
        ("currency", "USD"),
        ("statement_id", None),
    ],
)
def test_imported_values_are_locked(engine: Engine, column: str, value: object) -> None:
    with pytest.raises(IntegrityError, match="locked"):
        _set(engine, "imported", column, value)


def test_manual_and_soft_delete_stay_editable(engine: Engine) -> None:
    _set(engine, "manual", "amount_minor", -200)
    _set(engine, "imported", "deleted_at", _NOW)
    _set(engine, "imported", "amount_minor", -100)
