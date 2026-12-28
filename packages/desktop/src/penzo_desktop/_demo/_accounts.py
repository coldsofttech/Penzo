"""The accounts in the sample data, and their transactions."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import date

    from penzo.categories import CategoryInfo
    from penzo.family import FamilySession
    from penzo.transactions import NewTransaction

# How far back a monthly transaction goes when the file does not say.
_MONTHS = 24


def _add_accounts(session: FamilySession, profile: dict[str, Any]) -> None:
    """Give the signed-in profile its sample accounts and their transactions."""
    from datetime import date

    from penzo.accounts import AccountDetails

    accounts = profile.get("accounts", [])
    if not accounts:
        return
    categories = session.categories.list()
    today = date.today()
    for account in accounts:
        details = dict(account)
        opened = details.pop("opening_date", None)
        transactions = details.pop("transactions", [])
        created = session.accounts.create(
            AccountDetails(
                details.pop("name"),
                details.pop("type"),
                details.pop("currency"),
                details.pop("institution", None),
                opening_date=date.fromisoformat(opened) if opened else None,
                **details,
            )
        )
        entries = [entry for each in transactions for entry in _entries(each, categories, today)]
        session.transactions.add_many(created.id, entries)


def _entries(
    transaction: dict[str, Any], categories: list[CategoryInfo], today: date
) -> Iterator[NewTransaction]:
    """Yield one transaction of the file, once for each of its dates."""
    from penzo.transactions import NewTransaction

    category_id = None
    if "category" in transaction:
        from penzo_desktop._demo._catalog import _category_id

        category_id = _category_id(
            categories, transaction["category"], transaction.get("subcategory")
        )
    for day in _dates(transaction, today):
        yield NewTransaction(
            day,
            transaction["amount_minor"],
            description=transaction["description"],
            merchant=transaction.get("merchant"),
            category_id=category_id,
            note=transaction.get("note"),
        )


def _dates(transaction: dict[str, Any], today: date) -> Iterator[date]:
    """Yield the dates of a transaction, counted back from ``today`` so the data stays recent."""
    from datetime import date, timedelta

    if "days_ago" in transaction:
        yield today - timedelta(days=transaction["days_ago"])
        return
    this_month = today.year * 12 + today.month - 1
    for back in range(transaction.get("months", _MONTHS)):
        year, month = divmod(this_month - back, 12)
        day = date(year, month + 1, transaction["day_of_month"])
        if day <= today:
            yield day
