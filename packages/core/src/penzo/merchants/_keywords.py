"""The words that recognise a merchant: those shipped, and those a family adds."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from penzo.family._session import FamilySession

__all__: list[str] = []

_MAX_KEYWORDS = 20
_MIN_LENGTH = 2
_MAX_LENGTH = 60


def _shipped_words(family: FamilySession) -> dict[str, tuple[str, ...]]:
    """Return the words of each shipped merchant, by its id."""
    from ._seed import _merchant_id, _shipped

    return {_merchant_id(each["name"]): tuple(each.get("match") or ()) for each in _shipped(family)}


def _clean_keywords(values: Iterable[str], shipped: Iterable[str]) -> list[str]:
    """Return the words to save: tidied, without repeats or ones the merchant already has.

    Raises:
        CategoryError: If a word is too short or long, or there are too many.
    """
    from penzo.categories._errors import CategoryError

    known = {word.casefold() for word in shipped}
    words: list[str] = []
    for value in values:
        word = " ".join(value.split()).casefold()
        if not _MIN_LENGTH <= len(word) <= _MAX_LENGTH:
            raise CategoryError(f"A keyword needs {_MIN_LENGTH} to {_MAX_LENGTH} characters.")
        if word not in known:
            known.add(word)
            words.append(word)
    if len(words) > _MAX_KEYWORDS:
        raise CategoryError(f"A merchant can have up to {_MAX_KEYWORDS} keywords of your own.")
    return words


def _check_may_add(family: FamilySession, words: list[str], before: list[str]) -> None:
    """Refuse new words without Pro. Those already there can still be kept or removed.

    Raises:
        CategoryLimitError: If a word is new and the plan does not allow it.
    """
    if set(words) - set(before) and not family.merchants.keywords_allowed():
        from penzo.categories._errors import CategoryLimitError

        raise CategoryLimitError("Adding your own keywords needs Penzo Pro.")
