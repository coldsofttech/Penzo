"""Checking for, installing and loading updates from the feed."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._errors import FeedError
from ._model import FeedProfile, FeedStatus

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ._manifest import _Entry, _Manifest

__all__: list[str] = []


class Feed:
    """The signed feed of bank profiles and releases.

    Only ``check`` and ``install`` use the network.
    """

    def __init__(
        self,
        folder: Path,
        *,
        keys: dict[str, str] | None = None,
        download: Callable[[str, int, float], bytes] | None = None,
    ) -> None:
        from penzo._config import _load_table

        from ._download import _download
        from ._store import _Store

        self._config: dict[str, Any] = _load_table("feed.penzo.toml", "feed")
        self._keys = _load_table("feed.penzo.toml", "keys") if keys is None else keys
        self._fetch = download or _download
        self._store = _Store(folder)

    def status(self) -> FeedStatus:
        """Return whether the feed is set up and checked on start. Nothing is downloaded."""
        return FeedStatus(bool(self._keys), self._store._settings()["auto_check"])

    def set_auto_check(self, enabled: bool) -> FeedStatus:
        """Say whether an app should check for updates when it starts."""
        self._store._save(auto_check=bool(enabled))
        return self.status()

    def check(self) -> FeedStatus:
        """Download the manifest and return what is new.

        Raises:
            FeedError: If the feed is not set up or cannot be trusted.
            FeedUnavailableError: If it cannot be downloaded.
        """
        from penzo import __version__

        from ._manifest import _version

        manifest = self._latest()[0]
        changed = self._changed(manifest)
        release = manifest.release
        newer = release is not None and _version(release) > _version(__version__)
        return self.status()._replace(
            profiles=tuple(FeedProfile(e.id, e.name, e.id[:2].upper()) for e in changed),
            release_version=release if newer else None,
            release_url=f"{self._config['releases_url']}/tag/v{release}" if newer else None,
        )

    def install(self) -> FeedStatus:
        """Download, verify and use the feed's bank profiles.

        Raises:
            FeedError: If anything does not match the signed manifest. Nothing is changed.
            FeedUnavailableError: If a file cannot be downloaded.
        """
        from penzo import __version__
        from penzo.importers._profiles._load import _check

        manifest, raw, signature = self._latest()
        files = {"manifest.json": raw, "manifest.sig": signature}
        for entry in self._compatible(manifest):
            if entry.sha256 == self._bundled_digest(entry.id):
                continue
            data = self._get(f"profiles/{entry.id}.toml", entry.size)
            self._match(entry, data)
            try:
                _check(entry.id, data)
            except Exception as exc:
                raise FeedError(f"The profile {entry.id} is not valid.") from exc
            files[f"profiles/{entry.id}.toml"] = data
        files["penzo_version"] = __version__.encode()
        self._store._write(files)
        self._store._save(sequence=manifest.sequence)
        self._load()
        return self.check()

    def _load(self) -> None:
        """Use the installed profiles, after verifying them again.

        An update that does not verify, or was installed by another version of Penzo, is
        ignored and the bundled profiles are used.
        """
        from penzo.importers._profiles._load import _use_downloaded

        try:
            downloaded = self._read_installed()
        except FeedError as exc:
            import logging

            logging.getLogger(__name__).warning("Ignoring the installed update: %s", exc)
            downloaded = {}
        _use_downloaded(downloaded)

    def _read_installed(self) -> dict[str, bytes]:
        from penzo import __version__

        from ._manifest import _read

        store = self._store
        if not (self._keys and store._has_update()):
            return {}
        # A newer app carries newer profiles than an update installed before it.
        if store._read("penzo_version", 100) != __version__.encode():
            return {}
        manifest = _read(
            store._read("manifest.json", self._config["manifest_max_bytes"]),
            store._read("manifest.sig", 1024),
            self._keys,
            self._config,
        )
        found = {}
        for entry in self._compatible(manifest):
            if entry.sha256 == self._bundled_digest(entry.id):
                continue
            data = store._read(f"profiles/{entry.id}.toml", entry.size)
            self._match(entry, data)
            found[entry.id] = data
        return found

    def _latest(self) -> tuple[_Manifest, bytes, bytes]:
        from ._manifest import _read

        if not self._keys:
            raise FeedError("The update feed is not set up in this version of Penzo.")
        raw = self._get("manifest.json", self._config["manifest_max_bytes"])
        signature = self._get("manifest.sig", 1024)
        manifest = _read(raw, signature, self._keys, self._config)
        # An old manifest, though signed, must not undo a newer one.
        if manifest.sequence < self._store._settings()["sequence"]:
            raise FeedError("The update feed is older than the one already installed.")
        return manifest, raw, signature

    def _get(self, name: str, max_bytes: int) -> bytes:
        return self._fetch(self._config["url"] + name, max_bytes, self._config["timeout_seconds"])

    def _compatible(self, manifest: _Manifest) -> list[_Entry]:
        """Return the profiles this version of Penzo can read."""
        from penzo import __version__
        from penzo.importers._profiles._load import _schema

        from ._manifest import _version

        current, schema = _version(__version__), _schema()["schema"]
        return [
            entry
            for entry in manifest.profiles
            if entry.schema == schema and _version(entry.min_penzo) <= current
        ]

    def _changed(self, manifest: _Manifest) -> list[_Entry]:
        from penzo.importers._profiles._load import _current

        from ._manifest import _digest

        def _same(entry: _Entry) -> bool:
            data = _current(entry.id)
            return data is not None and _digest(data) == entry.sha256

        return [entry for entry in self._compatible(manifest) if not _same(entry)]

    def _bundled_digest(self, profile_id: str) -> str | None:
        from penzo.importers._profiles._load import _bundled

        from ._manifest import _digest

        data = _bundled(profile_id)
        return None if data is None else _digest(data)

    def _match(self, entry: _Entry, data: bytes) -> None:
        from ._manifest import _digest

        if len(data) > entry.size or _digest(data) != entry.sha256:
            raise FeedError(f"The profile {entry.id} does not match the signed manifest.")
