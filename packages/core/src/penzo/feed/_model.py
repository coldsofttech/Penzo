"""What the feed offers, as returned to callers."""

from __future__ import annotations

from typing import NamedTuple

__all__: list[str] = []


class FeedProfile(NamedTuple):
    """A bank profile file that the feed has a newer or new copy of."""

    id: str
    name: str
    country: str


class FeedStatus(NamedTuple):
    """The state of the feed on this computer.

    ``profiles`` and the release are filled in only after a check.
    """

    configured: bool
    auto_check: bool
    profiles: tuple[FeedProfile, ...] = ()
    release_version: str | None = None
    release_url: str | None = None
