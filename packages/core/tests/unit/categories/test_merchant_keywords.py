"""Words a family adds to merchants."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from penzo.categories import CategoryError, CategoryLimitError

if TYPE_CHECKING:
    from penzo.family._session import FamilySession


@pytest.fixture
def pro(session: FamilySession, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(type(session._families), "_merchant_keywords", lambda self: True)


def _tesco(session: FamilySession):  # type: ignore[no-untyped-def]
    return next(each for each in session.merchants.list() if each.name == "Tesco")


def test_free_cannot_add_keywords(session: FamilySession) -> None:
    with pytest.raises(CategoryLimitError, match="needs Penzo Pro"):
        session.merchants.update(_tesco(session).id, added_keywords=["clubcard"])


@pytest.mark.usefixtures("pro")
def test_pro_adds_and_removes_its_own_beside_the_shipped(session: FamilySession) -> None:
    saved = session.merchants.update(_tesco(session).id, added_keywords=[" Club  Card ", "tesco"])
    assert saved.keywords == ("tesco",)
    assert saved.added_keywords == ("club card",)
    assert _tesco(session).added_keywords == ("club card",)
    assert session.merchants.update(saved.id, added_keywords=[]).added_keywords == ()


@pytest.mark.usefixtures("pro")
def test_keywords_are_bounded(session: FamilySession) -> None:
    merchant = _tesco(session)
    with pytest.raises(CategoryError, match="characters"):
        session.merchants.update(merchant.id, added_keywords=["x"])
    with pytest.raises(CategoryError, match="up to 20"):
        session.merchants.update(merchant.id, added_keywords=[f"word {n}" for n in range(21)])


@pytest.mark.usefixtures("pro")
def test_an_added_keyword_recognises_the_merchant(session: FamilySession) -> None:
    session.merchants.update(_tesco(session).id, added_keywords=["clubcard"])
    result = session.category_rules.categorise("CARD PAYMENT CLUBCARD 4411")
    assert result.merchant == "Tesco"
    # Whole words only.
    assert session.category_rules.categorise("CLUBCARDS LTD").merchant != "Tesco"
