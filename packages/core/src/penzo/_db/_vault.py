from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

    from sqlalchemy.engine import Engine

__all__: list[str] = []


def _open_vault(path: Path, data_key: bytearray, *, create: bool = False) -> Engine:
    """Open one family's SQLCipher database and bring its schema up to date.

    The key is read from ``data_key`` on each connection, so wiping it stops new connections.
    Connections are not pooled, so none stays open with the key after use. Temporary data is
    kept in memory, so no plaintext reaches the disk.

    Args:
        path: Absolute path of the family database.
        data_key: The family's 256-bit data key.
        create: Make the file. Otherwise a missing file is an error, never a new empty one.

    Returns:
        Configured SQLAlchemy Engine.
    """
    import sqlcipher3
    from sqlalchemy import create_engine
    from sqlalchemy.pool import NullPool

    from ._files import _create_private_file
    from ._migrate import _upgrade

    if create:
        _create_private_file(path)
    elif not path.is_file():
        raise FileNotFoundError("The family's data file is missing.")

    def _connect() -> Any:
        if len(data_key) != 32:
            raise RuntimeError("The family is logged out.")
        connection = sqlcipher3.connect(str(path), timeout=30, check_same_thread=False)
        try:
            connection.execute("PRAGMA cipher_log_level = NONE")
            connection.execute(f"PRAGMA key = \"x'{data_key.hex()}'\"")
            connection.execute("PRAGMA cipher_memory_security = ON")
            connection.execute("PRAGMA temp_store = MEMORY")
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA secure_delete = ON")
        except BaseException:
            connection.close()
            raise
        return connection

    engine = create_engine(
        "sqlite://",
        module=sqlcipher3.dbapi2,
        creator=_connect,
        poolclass=NullPool,
        hide_parameters=True,
    )
    try:
        _upgrade(engine, "_vault_migrations")
    except BaseException:
        engine.dispose()
        raise
    return engine
