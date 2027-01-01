from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import os
    from pathlib import Path
    from typing import Any

    from penzo.addons._guides import _GuideTopic
    from penzo.addons._ui import _AddonUi
    from penzo.diagnostics import Diagnostics
    from penzo.families import Families, FamilySession
    from penzo.feed import Feed
    from penzo.licensing import Licensing
    from penzo.logs import LogSettings


class Client:
    """A client for the Penzo data on this computer."""

    def __init__(self, path: str | os.PathLike[str] | None = None) -> None:
        """Initialize the client.

        Args:
            path: Optional data folder. If not provided, uses the default
                per-user data folder.
        """
        import logging
        from pathlib import Path

        from sqlalchemy.orm import sessionmaker

        from penzo._db._engine import _make_engine
        from penzo._db._migrate import _upgrade
        from penzo._db._paths import _default_data_dir
        from penzo.families import Families
        from penzo.feed import Feed
        from penzo.licensing import Licensing
        from penzo.logs._setup import _start

        from ._host import _host_for

        folder = Path(path).absolute() if path is not None else _default_data_dir()
        _start(folder)
        self._engine = _make_engine(folder / "penzo.db")
        try:
            _upgrade(self._engine)
        except Exception:
            self._engine.dispose()
            raise
        self._sessions = sessionmaker(self._engine, expire_on_commit=False)
        host = _host_for(folder)
        self._families = Families(self._sessions, folder, host)
        self._host = host
        self._folder = folder
        self._license = Licensing(host)
        self._feed = Feed(folder)
        self._feed._load()
        logging.getLogger(__name__).info("Penzo data folder opened")

    @property
    def families(self) -> Families:
        """Get the families interface."""
        return self._families

    @property
    def license(self) -> Licensing:
        """Get the licence interface."""
        return self._license

    @property
    def feed(self) -> Feed:
        """Get the feed of bank profiles and releases."""
        return self._feed

    def diagnostics(self) -> Diagnostics:
        """Check this installation and describe it, without financial data."""
        from penzo.diagnostics import run

        return run(self._folder)

    def log_settings(self) -> LogSettings:
        """Get the log settings of this data folder."""
        from penzo.logs._setup import _load

        return _load(self._folder)

    def set_log_settings(self, settings: LogSettings) -> None:
        """Save the log settings of this data folder, and apply them."""
        from penzo.logs._setup import _save

        _save(self._folder, settings)

    def addon_ui(self) -> tuple[_AddonUi, ...]:
        """Get the screens that the licensed add-ons bring with them."""
        from penzo.addons._ui import _addon_ui

        return _addon_ui(self._host)

    def addon_ui_file(self, name: str, path: str) -> Path | None:
        """Get a script or stylesheet of a licensed add-on's screen, or ``None``."""
        from penzo.addons._ui import _addon_ui_file

        return _addon_ui_file(self._host, name, path)

    def guide_topics(self) -> tuple[_GuideTopic, ...]:
        """Get the user guide: the app's topics merged with those of licensed add-ons."""
        from penzo.addons._guides import _guide_topics

        return _guide_topics(self._host)

    def guide_image(self, source: str, name: str) -> Path | None:
        """Get a picture used by the user guide, or ``None``."""
        from penzo.addons._guides import _guide_image

        return _guide_image(self._host, source, name)

    def addon_actions(self) -> list[str]:
        """Get the names of the Pro actions that licensed add-ons carry out."""
        from penzo.addons._actions import _addon_actions

        return sorted(_addon_actions(self._host))

    def run_addon_action(
        self, name: str, session: FamilySession, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        """Run a Pro action for a signed-in profile.

        Raises:
            NotAllowedError: If no licensed add-on carries out ``name``.
        """
        from penzo.addons._actions import _run_addon_action

        return _run_addon_action(self._host, name, session, arguments)

    def close(self) -> None:
        """Log out every family, and close the database connections and the log file."""
        from penzo.logs._setup import _release

        self._families._logout_all()
        self._engine.dispose()
        _release(self._folder)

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
