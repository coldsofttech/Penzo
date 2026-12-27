"""What an icon is."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IconInfo:
    """A Bootstrap icon and the words it can be found by."""

    name: str
    categories: tuple[str, ...]
    tags: tuple[str, ...]
    premium: bool
