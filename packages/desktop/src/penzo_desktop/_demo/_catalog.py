"""The family's own categories and merchants in the sample data."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.categories import CategoryInfo
    from penzo.families import FamilySession


def _add_catalog(session: FamilySession, data: dict[str, Any]) -> None:
    """Add the sample categories, subcategories and merchants.

    The session must be the admin's. They wait for approval, as anything the admin adds does, except
    the categories another member's transactions use, which that member could not otherwise see.
    """
    used = {
        (str(entry.get("category", "")).casefold(), str(entry.get("subcategory", "")).casefold())
        for account in _member_accounts(data)
        for entry in account.get("transactions", [])
    }
    for category in data.get("categories", []):
        _add_category(session, category, used)
    merchants = data.get("merchants", [])
    if not merchants:
        return
    categories = session.categories.list()
    for merchant in merchants:
        session.merchants.create(
            merchant["name"],
            _category_id(categories, merchant["category"], merchant.get("subcategory")),
            type=merchant.get("type"),
            region=merchant.get("region"),
        )


def _member_accounts(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the accounts of everyone but the admin."""
    return [account for member in data.get("members", []) for account in member.get("accounts", [])]


def _add_category(
    session: FamilySession, category: dict[str, Any], used: set[tuple[str, str]]
) -> None:
    """Add a category, or only its subcategories when a built-in one already has the name."""
    details = {key: category[key] for key in ("type", "icon") if key in category}
    found = _find(session.categories.list(), category["name"], None)
    if found is None:
        found = session.categories.create(category["name"], **details)
        if any(name == found.name.casefold() for name, _ in used):
            session.categories.approve(found.id)
    elif details:
        from penzo_desktop._demo._file import _DemoDataError

        raise _DemoDataError(
            f"demo data: category {found.name!r} already exists, so give only its subcategories"
        )
    for sub in category.get("subcategories", []):
        created = session.categories.create(
            sub["name"], parent_id=found.id, icon=sub.get("icon", "tag")
        )
        if (found.name.casefold(), created.name.casefold()) in used:
            session.categories.approve(created.id)


def _find(categories: list[CategoryInfo], name: str, parent_id: str | None) -> CategoryInfo | None:
    """Return the category of this name under ``parent_id``, ignoring case."""
    wanted = name.strip().casefold()
    return next(
        (c for c in categories if c.parent_id == parent_id and c.name.casefold() == wanted), None
    )


def _category_id(categories: list[CategoryInfo], name: str, sub: str | None) -> str:
    """Return the id of the category named, or of its subcategory ``sub``."""
    found = _require(categories, name, None)
    return found.id if sub is None else _require(categories, sub, found.id).id


def _require(categories: list[CategoryInfo], name: str, parent_id: str | None) -> CategoryInfo:
    found = _find(categories, name, parent_id)
    if found is None:
        from penzo_desktop._demo._file import _DemoDataError

        raise _DemoDataError(f"demo data: there is no category {name!r}")
    return found
