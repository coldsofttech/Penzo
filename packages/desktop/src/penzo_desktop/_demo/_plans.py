"""The rules and regular payments in the sample data. Both need Pro."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from datetime import date

    from penzo import Client
    from penzo.families import FamilySession


def _next_day(day_of_month: int, today: date) -> date:
    """Return the next date, today included, that falls on this day of a month."""
    year, month = divmod(today.year * 12 + today.month - (today.day <= day_of_month), 12)
    return today.replace(year=year, month=month + 1, day=day_of_month)


def _add_plans(client: Client, session: FamilySession, profile: dict[str, Any]) -> None:
    """Give the signed-in profile its sample rules and regular payments."""
    rules = profile.get("rules", [])
    payments = profile.get("regular_payments", [])
    if not rules and not payments:
        return
    from datetime import date

    from penzo_desktop._demo._catalog import _category_id

    categories = session.categories.list()
    for rule in rules:
        session.category_rules.create(
            _category_id(categories, rule["category"], rule.get("subcategory")),
            text=rule["text"],
        )
    if not payments:
        return
    accounts = {each.name: each.id for each in session.accounts.list()}
    for payment in payments:
        details = dict(payment)
        account = details.pop("account")
        if account not in accounts:
            from penzo_desktop._demo._file import _DemoDataError

            raise _DemoDataError(f"demo data: there is no account {account!r}")
        due = _next_day(details.pop("day_of_month"), date.today())
        category = details.pop("category")
        client.run_addon_action(
            "regular-payments.save",
            session,
            {
                **details,
                "account_id": accounts[account],
                "category_id": _category_id(categories, category, details.pop("subcategory", None)),
                "next_due": due.isoformat(),
            },
        )
