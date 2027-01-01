from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine


def _upgrade(engine: Engine, scripts: str = "_migrations") -> None:
    """Upgrade the database to the latest revision in one locked transaction.

    Python's sqlite3 does not open a transaction before schema changes, so it is
    opened here. ``BEGIN IMMEDIATE`` takes the write lock first, so processes
    opening the same database wait their turn, and a failed migration leaves
    nothing behind.
    """
    from pathlib import Path

    from alembic import command
    from alembic.config import Config

    folder = Path(__file__).parent / scripts
    cfg = Config()
    cfg.set_main_option("script_location", str(folder))
    # The installed app ships .pyc files only, which Alembic skips unless told to read them.
    if not (folder / "env.py").exists():
        cfg.set_main_option("sourceless", "true")

    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        cfg.attributes["connection"] = connection
        connection.exec_driver_sql("BEGIN IMMEDIATE")
        try:
            command.upgrade(cfg, "head")
        except BaseException:
            connection.exec_driver_sql("ROLLBACK")
            raise
        connection.exec_driver_sql("COMMIT")


__all__: list[str] = []
