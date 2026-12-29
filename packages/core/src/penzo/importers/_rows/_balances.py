"""Checking a statement's running balance against its amounts."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from .._model import BalanceCheck, ImportRow

__all__: list[str] = []


def _check_balances(rows: Sequence[ImportRow], invert: bool = False) -> BalanceCheck:
    """Check each balance against the one before it and the amounts between them.

    Every row read from the file counts, saved or not; rows added by hand have no place in it.
    ``invert`` is for a file whose balance falls as money comes in, such as a card's.
    """
    from .._model import BalanceCheck

    ordered = sorted((row for row in rows if row.line is not None), key=lambda row: row.line or 0)
    sign = -1 if invert else 1
    forward = _walk(ordered, sign)
    backward = _walk(ordered[::-1], sign)
    # Files run oldest or newest first: the order that adds up more is used, then the dates.
    newest_first = backward[0] > forward[0]
    if backward[0] == forward[0] and ordered:
        first, last = ordered[0].date, ordered[-1].date
        newest_first = first is not None and last is not None and first > last
    matched, broken, unchecked = backward if newest_first else forward
    if broken:
        line, difference = broken
        return BalanceCheck("failed", line=line, difference_minor=difference)
    if unchecked:
        return BalanceCheck("incomplete")
    return BalanceCheck("passed" if matched else "not_checked")


def _walk(rows: list[ImportRow], sign: int) -> tuple[int, tuple[int | None, int] | None, bool]:
    """Walk rows oldest first.

    Returns how many balances added up, the line and difference of the first that did not, and
    whether an amount that could not be read left a stretch unchecked.
    """
    matched, broken, unchecked = 0, None, False
    previous: int | None = None
    total, unread = 0, False
    for row in rows:
        if row.amount_minor is None:
            unread = True
        else:
            total += sign * row.amount_minor
        if row.balance_minor is None:
            continue
        if previous is not None:
            difference = row.balance_minor - previous - total
            if unread:
                unchecked = True
            elif not difference:
                matched += 1
            elif broken is None:
                broken = (row.line, difference)
        previous, total, unread = row.balance_minor, 0, False
    return matched, broken, unchecked
