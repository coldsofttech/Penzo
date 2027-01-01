"""Categories the family chose, applied to later transactions of the same name."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _name(family: FamilySession, text: str | None) -> str:
    """Return the form an add-on compares names in, empty when none does."""
    from penzo._engine._text._clean import _tidy
    from penzo.addons._asked import _asked

    return str(_asked(family, "learned_name", _tidy(text or "")) or "")


def _direction(amount: object) -> str:
    return "in" if amount and amount > 0 else "out"  # type: ignore[operator]


def _learned(session: Session) -> dict[tuple[str, str], tuple[str, int, str | None]]:
    """Return the category, count and merchant learned for each direction and name."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow

    return {
        (row.direction, row.name): (row.category_id, row.hits, row.merchant)
        for row in session.scalars(select(_LearnedRow))
    }


def _recall(
    family: FamilySession,
    learned: dict[tuple[str, str], tuple[str, int, str | None]],
    direction: str,
    said: str | None,
) -> tuple[str, str | None] | None:
    """Return the learned category and merchant an add-on says to use."""
    from penzo.addons._asked import _asked

    name = _name(family, said)
    found = learned.get((direction, name))
    if found is None:
        return None
    entry = {"category_id": found[0], "hits": found[1], "merchant": found[2]}
    choice = _asked(family, "learned_choice", entry, name)
    return (choice["category_id"], choice["merchant"]) if choice else None


def _keys(family: FamilySession, changed: Iterable[Any]) -> set[tuple[str, str]]:
    """Return the direction and name each transaction is learned under."""
    return {
        (
            _direction(row.amount_minor),
            _name(family, row.merchant) or _name(family, row._bank_description),
        )
        for row in changed
    }


def _rename_keys(family: FamilySession, row: Any) -> set[tuple[str, str]]:
    """Return what a renamed transaction is learned under: the bank's wording first."""
    name = _name(family, row._bank_description) or _name(family, row.merchant)
    return {(_direction(row.amount_minor), name)}


def _learn(
    family: FamilySession,
    session: Session,
    keys: Iterable[tuple[str, str]],
    category_id: str,
    merchant: str | None = None,
) -> None:
    """Store what an add-on remembers under these names. Uncategorised may forget it."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _LearnedRow
    from penzo.addons._asked import _asked
    from penzo.data._helpers import new_id, utc_now
    from penzo.transactions._query._filters import _uncategorised

    chosen = None if category_id == _uncategorised() else category_id
    for direction, name in keys:
        if not name:
            continue
        row = session.scalar(
            select(_LearnedRow).where(_LearnedRow.direction == direction, _LearnedRow.name == name)
        )
        found = row and {"category_id": row.category_id, "hits": row.hits, "merchant": row.merchant}
        entry = _asked(family, "learned_entry", found, chosen, merchant)
        if entry is None:
            continue
        if not entry:
            if row:
                session.delete(row)
        elif row:
            for field, value in entry.items():
                setattr(row, field, value)
        else:
            session.add(
                _LearnedRow(
                    id=new_id(), created_at=utc_now(), direction=direction, name=name, **entry
                )
            )
        session.flush()
