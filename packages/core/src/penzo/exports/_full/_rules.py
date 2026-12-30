"""The rules the family's profiles wrote, with names in place of the ids inside them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

__all__: list[str] = []


def _named(values: dict[str, Any] | None, names: dict[str, dict[Any, str]]) -> dict[str, Any]:
    """Return ``values`` with each known ``..._id`` key replaced by its ``..._name``."""
    found: dict[str, Any] = {}
    for key, value in (values or {}).items():
        if key in names:
            found[f"{key.removesuffix('_id')}_name"] = names[key].get(value)
        else:
            found[key] = value
    return found


def _rules(
    session: Session, categories: dict[Any, str], owners: dict[Any, str]
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Return each rule's own values and the names to show with them, in the order tried."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _RuleRow
    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

    from ._records import _added, _values

    accounts = {row.id: row.name for row in session.scalars(select(_AccountRow))}
    names = {
        "owner_id": owners,
        "current_category_id": categories,
        "transfer_account_id": accounts,
    }
    rows = sorted(
        _added(session, _RuleRow), key=lambda row: (row.position is None, row.position or 0)
    )
    return [
        (
            {
                **_values(row),
                "order": order,
                "conditions": _named(row.conditions, names),
                "actions": _named(row.actions, names),
            },
            {
                "category_name": categories.get(row.category_id),
                "account_name": accounts.get(row.account_id),
            },
        )
        for order, row in enumerate(rows, 1)
    ]
