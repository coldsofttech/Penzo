"""The saved regular payments and income, with names in place of the ids inside them."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.families import FamilySession

__all__: list[str] = []

# The transactions linked or unlinked by hand are internal ids.
_SKIPPED = ("linked", "unlinked")


def _regular(
    family: FamilySession,
    accounts: list[Any],
    owners: dict[str, str | None],
    categories: dict[Any, str],
) -> dict[str, list[dict[str, Any]]]:
    """Return what is saved for each account, whether or not a license is active."""
    from penzo._db._table import _amount

    from ._records import _readable

    saved = family.addon_data("regular-payments")
    found: dict[str, list[dict[str, Any]]] = {"regular_payments": [], "regular_income": []}
    for account in accounts:
        currency = str(account.currency)
        for payment in saved.get(f"payments:{account.id}", []):
            # Ones saved before money in could be tracked are money out.
            kind = "regular_income" if payment.get("direction") == "in" else "regular_payments"
            kept = {key: value for key, value in payment.items() if key not in _SKIPPED}
            record = {
                **kept,
                "amount": _amount(payment["amount_minor"], currency),
                "currency": currency,
            }
            found[kind].append(
                _readable(
                    record,
                    profile=owners.get(account.id),
                    account_name=account.name,
                    category_name=categories.get(payment.get("category_id"), ""),
                )
            )
    return found
