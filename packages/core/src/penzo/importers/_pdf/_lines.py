"""Joining a page's words into lines of phrases, as the columns of a statement."""

from __future__ import annotations

import re
from typing import Any, NamedTuple

__all__: list[str] = []

_MONEY = re.compile(
    r"^[(\-+]?(?:[£$€₹]|Rs\.?|INR)?-?\d[\d,.' ]*[.,]\d{2}\)?-?(?:\s?(?:CR|DR|C|D))?$", re.IGNORECASE
)
_MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
_DATE = re.compile(
    rf"^(?:\d{{1,2}}[/.\-]\d{{1,2}}(?:[/.\-]\d{{2,4}})?|\d{{4}}-\d{{2}}-\d{{2}}"
    rf"|\d{{1,2}}[ \-]{_MONTH}(?:[ \-]\d{{2,4}})?|{_MONTH} ?\d{{1,2}}(?:,? \d{{4}})?)$",
    re.IGNORECASE,
)
_YEAR = re.compile(r"^(?:\d{2}|\d{4})$")


class _Phrase(NamedTuple):
    text: str
    x0: float
    x1: float


class _Line(NamedTuple):
    top: float
    height: float
    phrases: list[_Phrase]


def _is_money(text: str) -> bool:
    # A bracket closed but never opened ends a remark, such as "(fee of 1.00)".
    return bool(_MONEY.match(text)) and (")" not in text or "(" in text)


def _is_date(text: str) -> bool:
    return bool(_DATE.match(text))


def _phrases(words: list[dict[str, Any]]) -> list[_Phrase]:
    """Join words that are a space apart. A date or an amount stays on its own."""
    found: list[_Phrase] = []
    for word in sorted(words, key=lambda each: each["x0"]):
        text, x0, x1 = word["text"], word["x0"], word["x1"]
        last = found[-1] if found else None
        if (
            last is not None
            and x0 - last.x1 <= (word["bottom"] - word["top"]) * 0.6
            and not _is_money(text)
            and (not _is_date(last.text) or _YEAR.match(text))
        ):
            found[-1] = _Phrase(f"{last.text} {text}", last.x0, x1)
        else:
            found.append(_Phrase(text, x0, x1))
    return found


def _lines(words: list[dict[str, Any]]) -> list[_Line]:
    """Group a page's words into lines, top to bottom."""
    groups: list[list[dict[str, Any]]] = []
    for word in sorted(words, key=lambda each: each["top"]):
        if groups and word["top"] - groups[-1][0]["top"] <= 3:
            groups[-1].append(word)
        else:
            groups.append([word])
    return [
        _Line(group[0]["top"], group[0]["bottom"] - group[0]["top"], _phrases(group))
        for group in groups
    ]
