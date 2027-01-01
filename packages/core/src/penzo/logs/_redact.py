"""Removes sensitive values from text before it is logged.

This is a safety net. Callers must not pass amounts, names, merchants, descriptions or secrets to
a logger in the first place: a merchant or a person's name cannot be told from any other word.
"""

from __future__ import annotations

import re

__all__: list[str] = []

_MARK = "[redacted]"
_HIDDEN_KEYS = (
    r"password|passwd|secret|token|api[_-]?key|x-api-key|licen[cs]e[_-]?key|recovery[_-]?key"
    r"|authorization|cookie"
)
# In order: the earlier patterns take whole values that the later ones would only cut up.
_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    # What a database error lists as the values of its statement.
    (re.compile(r"\[parameters: .*?\](?=\s*(\(|$))", re.DOTALL), f"[parameters: {_MARK}]"),
    # The query of a web address, which holds searches, merchants and amounts.
    (re.compile(r"\?[\w%.\-]+=[^\s\"']*"), f"?{_MARK}"),
    (re.compile(r"(?i)\bbearer\s+[\w.\-+/=]+"), f"Bearer {_MARK}"),
    (
        re.compile(rf"(?i)\b({_HIDDEN_KEYS})([\"']?\s*[=:]\s*)(\"[^\"]*\"|'[^']*'|[^\s,;&}}\]]+)"),
        rf"\1\2{_MARK}",
    ),
    (re.compile(r"[\w.+\-]+@[\w\-]+(\.[\w\-]+)+"), _MARK),
    # IBANs, then sort codes and card numbers written in groups.
    (re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b"), _MARK),
    (re.compile(r"(?<![\w-])\d{2}-\d{2}-\d{2}(?![\w-])"), _MARK),
    (re.compile(r"(?<![\w-])(?:\d{4}[ -]){3}\d{1,4}(?![\w-])"), _MARK),
    # Money: with a currency sign or code, or with two decimal places.
    (re.compile(r"(?:[£$€₹¥]|\b(?:GBP|USD|EUR|INR)\b)\s?-?\d[\d,]*(?:\.\d+)?"), _MARK),
    (re.compile(r"(?<![\w.:])-?\d{1,3}(?:,\d{2,3})*\d*\.\d{2}(?![\w.])"), _MARK),
    # Account numbers and other long numbers.
    (re.compile(r"(?<![\w-])\d{6,}(?![\w-])"), _MARK),
    # The name of the person in a home folder path.
    (re.compile(r"(?i)((?:[a-z]:)?[\\/](?:users|home)[\\/])[^\\/\s\"']+"), r"\1~"),
)


def _redact(text: str) -> str:
    """Return ``text`` with every sensitive value it can recognise replaced."""
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text
