from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os

    from penzo.family import Families


class Client:
    """A client for interacting with the Penzo database."""

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        """Initialize the client.

        Args:
            path: Optional path to the database file. If not provided, uses
                the default per-user data directory.
        """
        from sqlalchemy.orm import sessionmaker

        from penzo._db._engine import _make_engine
        from penzo._db._migrate import _upgrade
        from penzo.family import Families

        from ._host import _host_for

        self._engine = _make_engine(path)
        try:
            _upgrade(self._engine)
        except Exception:
            self._engine.dispose()
            raise
        self._sessions = sessionmaker(self._engine, expire_on_commit=False)
        self._family = Families(self._sessions, _host_for(self._engine.url.database))

    @property
    def family(self) -> Families:
        """Get the families interface."""
        return self._family

    def close(self) -> None:
        """Close the client's database connection."""
        self._engine.dispose()

    def __enter__(self) -> Client:
        """Enter a context manager."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Exit a context manager."""
        self.close()


def client(path: str | os.PathLike[str] | None = None) -> Client:
    """Create a new Penzo client.

    Args:
        path: Optional path to the database file. If not provided, uses
            the default per-user data directory.

    Returns:
        A new Client instance.
    """
    return Client(path)


__all__ = ["Client", "client"]
