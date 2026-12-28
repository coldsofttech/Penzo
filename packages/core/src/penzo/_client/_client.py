from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os

    from penzo.family import Families
    from penzo.feed import Feed
    from penzo.licensing import Licensing


class Client:
    """A client for the Penzo data on this computer."""

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        """Initialize the client.

        Args:
            path: Optional data folder. If not provided, uses the default
                per-user data folder.
        """
        from pathlib import Path

        from sqlalchemy.orm import sessionmaker

        from penzo._db._engine import _make_engine
        from penzo._db._migrate import _upgrade
        from penzo._db._paths import _default_data_dir
        from penzo.family import Families
        from penzo.feed import Feed
        from penzo.licensing import Licensing

        from ._host import _host_for

        folder = Path(path).absolute() if path is not None else _default_data_dir()
        self._engine = _make_engine(folder / "penzo.db")
        try:
            _upgrade(self._engine)
        except Exception:
            self._engine.dispose()
            raise
        self._sessions = sessionmaker(self._engine, expire_on_commit=False)
        host = _host_for(folder)
        self._family = Families(self._sessions, folder, host)
        self._license = Licensing(host)
        self._feed = Feed(folder)
        self._feed._load()

    @property
    def family(self) -> Families:
        """Get the families interface."""
        return self._family

    @property
    def license(self) -> Licensing:
        """Get the licence interface."""
        return self._license

    @property
    def feed(self) -> Feed:
        """Get the feed of bank profiles and releases."""
        return self._feed

    def close(self) -> None:
        """Log out every family and close the database connections."""
        self._family._logout_all()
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
        path: Optional data folder. If not provided, uses the default
            per-user data folder.

    Returns:
        A new Client instance.
    """
    return Client(path)


__all__ = ["Client", "client"]
