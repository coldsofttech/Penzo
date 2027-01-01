"""Removing a category and moving what pointed at it."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from .._repo import Categories

__all__: list[str] = []


def _destination(
    categories: Categories,
    session: Session,
    row: Any,
    gone: set[str],
    into: str | None,
    locked: frozenset[str],
) -> str | None:
    """Return the category that takes over, or None for Uncategorised."""
    from .._errors import CategoryError
    from .._plans._plan import _check_unlocked
    from ._seed import _key_id

    if row.parent_id is not None:
        if into not in (None, row.parent_id):
            raise CategoryError("A subcategory's transactions go to its category.")
        return str(row.parent_id)
    if into is None or into == _key_id("other.uncategorised"):
        return None
    target = categories._row(session, into)
    if target.id in gone:
        raise CategoryError("Choose a category that is not being removed.")
    if target.type != row.type:
        raise CategoryError("Choose a category of the same type.")
    if row.owner_id is None and target.owner_id is not None:
        raise CategoryError("Choose a category the family shares.")
    _check_unlocked(target, locked)
    return str(target.id)


def _remove(
    categories: Categories,
    session: Session,
    row: Any,
    into: str | None,
    locked: frozenset[str],
) -> None:
    """Remove the category and its subcategories, moving what pointed at them."""
    from penzo._db._vault_migrations._tables._category_tables import _MerchantRow, _RuleRow
    from penzo.data._helpers import utc_now

    from ._learned_moves import _move_learned
    from ._lines import _linked, _move_lines, _repoint
    from ._seed import _key_id

    gone = [row, *(each for each in categories._rows(session) if each.parent_id == row.id)]
    ids = {each.id for each in gone}
    target = _destination(categories, session, row, ids, into, locked)
    _move_learned(categories._family, session, ids, target)
    now = utc_now()
    for each in gone:
        each.deleted_at = now
    if target is not None:
        _repoint(session, ids, target)
        return
    for rule in _linked(session, _RuleRow, ids):
        rule.deleted_at = now
    for merchant in _linked(session, _MerchantRow, ids):
        merchant.category_id = None
    _move_lines(session, ids, _key_id("other.uncategorised"))
