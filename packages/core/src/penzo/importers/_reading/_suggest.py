"""Guessing which account a statement belongs to from the numbers in it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.accounts import Account

__all__: list[str] = []


def _mentions(account: Account, text: str) -> bool:
    import re

    number = account.account_number
    # Spaces and dashes are often written inside a number.
    spaced = r"[ -]?".join(map(re.escape, number or ""))
    if number and len(number) >= 6 and re.search(rf"(?<!\d){spaced}(?!\d)", text):
        return True
    ending = (account.card_ending or "")[-4:]
    # Four digits alone could be anything, so they must follow a mask such as **** or XXXX.
    return bool(ending) and bool(re.search(rf"[*xX•]{{2,}}[ -]?{re.escape(ending)}(?!\d)", text))


def _suggest(accounts: list[Account], text: str) -> str | None:
    """Return the id of the only account the text mentions, or None."""
    found = [a.id for a in accounts if not a.read_only and _mentions(a, text)]
    return found[0] if len(found) == 1 else None


def _suggest_from_file(accounts: list[Account], data: bytes) -> str | None:
    """Return the id of the only account a CSV or PDF statement mentions, or None."""
    from .._csv import _decode
    from .._errors import PasswordRequiredError
    from .._pdf._open import _is_pdf
    from .._pdf._read import _pdf_text

    if not _is_pdf(data):
        return _suggest(accounts, _decode(data))
    try:
        text = _pdf_text(data)
    except PasswordRequiredError:
        # Which account's password to use is what is being asked.
        return None
    return _suggest(accounts, text)
