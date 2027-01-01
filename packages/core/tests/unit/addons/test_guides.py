from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from penzo.addons import _discover
from penzo.addons._guides import _guide_image, _guide_topics
from penzo.addons._helpers import set_guides_folder

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def _topic(folder: Path, name: str, header: str, body: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.md").write_text(f"---\n{header}\n---\n{body}\n", encoding="utf-8")


def _addon(folder: Path) -> SimpleNamespace:
    spec = SimpleNamespace(id="extra")
    license_ = SimpleNamespace(kit=SimpleNamespace(spec=spec))
    return SimpleNamespace(guides=lambda: str(folder), license=license_)


@pytest.fixture
def guides(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    own, extra = tmp_path / "own", tmp_path / "extra"
    _topic(own, "a", "id: a\ntitle: Accounts\norder: 10", "Free text")
    _topic(extra, "replace", "id: a\ntitle: Other\norder: 1", "Replaced")
    _topic(extra, "more", "extends: a", "Added text")
    _topic(extra, "b", "id: b\ntitle: Budgets\norder: 5", "New")
    (own / "images").mkdir()
    (own / "images" / "a.webp").write_bytes(b"x")
    monkeypatch.setattr(_discover, "_load_addons", lambda host: [_addon(extra)])
    set_guides_folder(own)
    yield own
    set_guides_folder(None)


def test_add_ons_add_topics_and_text_but_replace_nothing(guides: Path) -> None:
    topics = _guide_topics(None)

    assert [topic.title for topic in topics] == ["Budgets", "Accounts"]
    assert [(part.source, part.body) for part in topics[1].parts] == [
        ("penzo", "Free text"),
        ("extra", "Added text"),
    ]


def test_only_webp_pictures_of_a_guide_are_served(guides: Path) -> None:
    assert _guide_image(None, "penzo", "a.webp") == (guides / "images" / "a.webp").resolve()
    assert _guide_image(None, "penzo", "../a.md") is None
    assert _guide_image(None, "unknown", "a.webp") is None
