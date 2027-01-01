"""The user guide: topics read from Markdown files, merged across the app and its add-ons.

A topic file starts with a header between two ``---`` lines. It names an ``id``, ``title``,
``section`` and ``order``, or ``extends`` with the ``id`` of a topic to add text to.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

__all__: list[str] = []

_IMAGE_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*\.webp")


@dataclass(frozen=True)
class _GuidePart:
    """The Markdown one source brings to a topic."""

    source: str
    body: str


@dataclass(frozen=True)
class _GuideTopic:
    """One page of the user guide."""

    id: str
    title: str
    section: str
    order: int
    parts: tuple[_GuidePart, ...]


def _parse(text: str) -> tuple[dict[str, str], str]:
    """Split a topic file into its header and its Markdown; no header gives an empty one."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            pairs = (item.partition(":") for item in lines[1:index])
            header = {key.strip(): value.strip() for key, _, value in pairs}
            return header, "\n".join(lines[index + 1 :]).strip()
    return {}, text


def _guide_topics(host: object | None) -> tuple[_GuideTopic, ...]:
    """Return every topic, in order. An add-on adds topics or text, and replaces neither."""
    from ._guide_folders import _guide_folders

    topics: dict[str, tuple[dict[str, str], list[_GuidePart]]] = {}
    additions: list[tuple[str, _GuidePart]] = []
    for source, folder in _guide_folders(host):
        for file in sorted(folder.glob("*.md")):
            try:
                header, body = _parse(file.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeError):
                continue
            part = _GuidePart(source, body)
            if header.get("extends"):
                additions.append((header["extends"], part))
            elif header.get("id") and header.get("title"):
                topics.setdefault(header["id"], (header, [part]))
    for topic_id, part in additions:
        if topic_id in topics:
            topics[topic_id][1].append(part)
    found = [
        _GuideTopic(
            id=topic_id,
            title=header["title"],
            section=header.get("section", ""),
            order=int(header["order"]) if header.get("order", "").isdigit() else 1000,
            parts=tuple(parts),
        )
        for topic_id, (header, parts) in topics.items()
    ]
    return tuple(sorted(found, key=lambda topic: (topic.order, topic.title)))


def _guide_image(host: object | None, source: str, name: str) -> Path | None:
    """Return a WebP picture of one source's guide, or ``None``."""
    from ._guide_folders import _guide_folders

    if not _IMAGE_NAME.fullmatch(name):
        return None
    for found, folder in _guide_folders(host):
        if found == source:
            images = (folder / "images").resolve()
            file = (images / name).resolve()
            if file.is_relative_to(images) and file.is_file():
                return file
    return None
