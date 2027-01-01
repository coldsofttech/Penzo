from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy.engine import Engine

__all__: list[str] = []


def _make_engine(path: Path) -> Engine:
    """Create the engine for the unencrypted family index.

    The file is created for its owner only, and foreign keys are enforced.

    Args:
        path: Absolute path of the index database.

    Returns:
        Configured SQLAlchemy Engine.
    """
    from sqlalchemy import create_engine, event
    from sqlalchemy.engine import URL

    from ._files import _create_private_file

    _create_private_file(path)
    url = URL.create("sqlite", database=str(path))
    engine = create_engine(url, connect_args={"timeout": 30}, hide_parameters=True)

    @event.listens_for(engine, "connect")
    def _set_pragma(dbapi_connection: Any, _record: object) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("PRAGMA secure_delete = ON")
        cursor.close()

    return engine
