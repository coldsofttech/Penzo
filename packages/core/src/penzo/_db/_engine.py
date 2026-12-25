from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import os

    from sqlalchemy.engine import Engine

__all__: list[str] = []


def _make_engine(path: str | os.PathLike[str] | None) -> Engine:
    """Create a SQLAlchemy engine for the given database path.

    If path is None, use the default database path.
    For file-based databases, ensure the parent directory exists.
    For in-memory databases, use StaticPool with check_same_thread=False.
    Register a connect event listener to enable foreign key constraints.

    Args:
        path: Database path or None for default.

    Returns:
        Configured SQLAlchemy Engine.
    """
    import contextlib
    import os

    from sqlalchemy import create_engine, event
    from sqlalchemy.engine import URL
    from sqlalchemy.pool import StaticPool

    from ._paths import _default_db_path

    if path is None:
        path = _default_db_path()
    text = os.fspath(path)
    memory = text == ":memory:"

    if memory:
        url = URL.create("sqlite", database=":memory:")
        engine = create_engine(
            url,
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
        )
    else:
        abs_path = os.path.abspath(text)
        # Owner-only from the start, so the data is never briefly readable by others.
        os.makedirs(os.path.dirname(abs_path), mode=0o700, exist_ok=True)
        os.close(os.open(abs_path, os.O_RDONLY | os.O_CREAT, 0o600))
        with contextlib.suppress(OSError):
            os.chmod(abs_path, 0o600)
        url = URL.create("sqlite", database=abs_path)
        engine = create_engine(url, connect_args={"timeout": 30})

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection: Any, _record: object) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    return engine
