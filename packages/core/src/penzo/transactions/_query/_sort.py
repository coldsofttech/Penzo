"""The order a page of transactions can be listed in."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.accounts import Account

__all__: list[str] = []

_SORTS = (
    "date",
    "amount",
    "merchant",
    "description",
    "category",
    "subcategory",
    "account",
    "note",
    "currency",
)


def _order(sort: str, accounts: dict[str, Account], category: Any, parent: Any) -> tuple[Any, ...]:
    """Return what to order by; ``category`` and ``parent`` are the joined category tables."""
    from sqlalchemy import case, func

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    if sort == "account":
        # Ranked here, so names compare the same way whatever their capitals.
        named = sorted(accounts.values(), key=lambda each: each.name.casefold())
        ranks = {each.id: rank for rank, each in enumerate(named)}
        return (case(ranks, value=_TxnRow.account_id) if ranks else _TxnRow.account_id,)
    # A top category has no parent, so its own name is the category.
    top = func.lower(func.coalesce(parent.name, category.name))
    sub = func.lower(case((parent.name.is_(None), ""), else_=category.name))
    columns = {
        "date": (_TxnRow.date,),
        "amount": (_TxnRow.amount_minor,),
        "merchant": (func.lower(_TxnRow.merchant),),
        "description": (func.lower(_TxnRow.description),),
        "category": (top, sub),
        "subcategory": (sub, top),
        "note": (func.lower(_TxnLineRow.note),),
        "currency": (_TxnRow.currency,),
    }
    return columns[sort]
