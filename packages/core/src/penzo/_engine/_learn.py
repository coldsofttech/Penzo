"""Categories the family chose, applied to later transactions of the same name."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy.orm import Session

__all__: list[str] = []

# Merchants Penzo fills in itself say nothing about what was bought.
_GENERAL = frozenset({"", "other", "employer"})


def _name(text: str | None) -> str:
    """Return the form names are compared in, without payment prefixes and references."""
    from ._clean import _tidy

    name = _tidy(text or "").casefold()[:100]
    return "" if name in _GENERAL else name


def _direction(amount: object) -> str:
    return "in" if amount and amount > 0 else "out"  # type: ignore[operator]


def _learned(session: Session) -> dict[tuple[str, str], str]:
    """Return the learned category of each direction and name."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow

    return {
        (row.direction, row.name): row.category_id for row in session.scalars(select(_LearnedRow))
    }


def _learn(session: Session, changed: Iterable[Any], category_id: str) -> None:
    """Remember the category given to these transactions. Uncategorised forgets it."""
    from sqlalchemy import delete
    from sqlalchemy.dialects.sqlite import insert

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow
    from penzo.data import new_id, utc_now
    from penzo.transactions._query._filters import _uncategorised

    names = {
        (_direction(row.amount_minor), _name(row.merchant) or _name(row._bank_description))
        for row in changed
    }
    for direction, name in names:
        if not name:
            continue
        if category_id == _uncategorised():
            same = (_LearnedRow.direction == direction, _LearnedRow.name == name)
            session.execute(delete(_LearnedRow).where(*same))
            continue
        row = insert(_LearnedRow).values(
            id=new_id(),
            created_at=utc_now(),
            direction=direction,
            name=name,
            category_id=category_id,
        )
        session.execute(
            row.on_conflict_do_update(
                index_elements=["direction", "name"], set_={"category_id": category_id}
            )
        )
