"""What the full export holds: what the family entered, never what Penzo ships with."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []

# Worked out by Penzo, or only about what the screen may do: not the family's own data.
_ACCOUNT_SKIPPED = ("read_only", "net_minor", "net_date", "statements", "transactions")
_ROW_SKIPPED = ("deleted_at", "dismissed", "key", "system", "position", "icon")
# Who owns a bank, merchant or category that no one profile holds.
_SHARED_OWNER = "Family"


def _without(record: Any, skipped: tuple[str, ...]) -> dict[str, Any]:
    from dataclasses import asdict

    return {name: value for name, value in asdict(record).items() if name not in skipped}


def _readable(record: dict[str, Any], **names: Any) -> dict[str, Any]:
    """Return a record with names in place of Penzo's internal ids, which mean nothing outside."""
    kept = {key: value for key, value in record.items() if key != "id" and not key.endswith("_id")}
    return {**names, **kept}


def _values(row: Any) -> dict[str, Any]:
    names = [column.key for column in row.__table__.columns]
    return {name: getattr(row, name) for name in names if name not in _ROW_SKIPPED}


def _added(session: Session, table: Any, *conditions: Any) -> list[Any]:
    """Return the rows of a table that the family added and still has, oldest first."""
    from sqlalchemy import select

    query = select(table).where(table.deleted_at.is_(None), table.dismissed.is_(False), *conditions)
    return list(session.scalars(query.order_by(table.created_at, table.id)))


def _lists(
    family: FamilySession, owners: dict[Any, str], everyone: bool
) -> tuple[dict[str, list[dict[str, Any]]], dict[Any, str]]:
    """Return the banks, merchants, categories and rules that the family's profiles added,
    with every category's name by its id."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
    from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow

    from ._rules import _rules

    with family._sessions()() as session:
        # Built-in categories are named where the family's own items use them.
        names = {row.id: row.name for row in session.scalars(select(_CategoryRow))}
        categories = _added(
            session, _CategoryRow, _CategoryRow.key.is_(None), _CategoryRow.system.is_(False)
        )
        merchants = _added(session, _MerchantRow, _MerchantRow.system.is_(False))
        found: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {
            "banks_and_companies": [(_values(row), {}) for row in _added(session, _InstitutionRow)],
            "merchants": [
                (_values(row), {"category_name": names.get(row.category_id)}) for row in merchants
            ],
            "categories": [
                (_values(row), {"parent_name": names.get(row.parent_id)}) for row in categories
            ],
            "rules": _rules(session, names, owners),
        }
    if not everyone:
        me = family.profile_id
        found = {kind: [r for r in rows if r[0]["owner_id"] == me] for kind, rows in found.items()}
    lists = {
        kind: [
            _readable(values, owner=owners.get(values["owner_id"], _SHARED_OWNER), **extra)
            for values, extra in rows
        ]
        for kind, rows in found.items()
    }
    return lists, names


def _family_settings(family: FamilySession) -> dict[str, Any]:
    return {
        "name": family.family.name,
        "tax_region": family.tax_region,
        "main_currency": family.main_currency,
        "family_transfers": family.family_transfers,
        "month_start_day": family.month_start_day,
        "week_start_day": family.week_start_day,
    }


def _records(
    family: FamilySession, statement_files: dict[str, str], everyone: bool
) -> dict[str, list[dict[str, Any]]]:
    """Return every kind of record, by name, for every profile or the signed-in one."""
    from penzo._db._table import _all_transactions, _amount

    from .._regular import _links
    from ._regular import _regular

    profiles = family.profiles.list(include_archived=True)
    if not everyone:
        profiles = [each for each in profiles if each.id == family.profile_id]
    owners = {each.id: each.name for each in profiles}
    accounts = family.accounts.list(include_closed=True, everyone=everyone)
    holders = {each.id: owners.get(each.profile_id) for each in accounts}
    transactions, _ = _all_transactions(family, descending=False, everyone=everyone)
    linked = _links(family, everyone=everyone)
    lists, categories = _lists(family, owners, everyone)
    return {
        "family_settings": [_family_settings(family)] if everyone else [],
        "profiles": [_readable(_without(each, ("avatar",))) for each in profiles],
        "accounts": [
            _readable(_without(each, _ACCOUNT_SKIPPED), profile=owners.get(each.profile_id))
            for each in accounts
        ],
        "transactions": [
            _readable(
                {
                    **_without(each, ("editable", "has_statement")),
                    "amount": _amount(each.amount_minor, each.currency),
                    "statement_file": statement_files.get(each.id, ""),
                    **({} if linked is None else {"regular_payment": linked.get(each.id, "")}),
                },
                profile=holders.get(each.account_id),
                is_fee=each.fee_of_id is not None,
            )
            for each in transactions
        ],
        **lists,
        **_regular(family, accounts, holders, categories),
    }
