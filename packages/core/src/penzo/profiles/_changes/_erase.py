"""Erasing a profile for good: its details, accounts and everything only it could see."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.families import FamilySession

__all__: list[str] = []


def _erase(session: Session, profile_id: str, heir_id: str | None = None) -> None:
    """Delete a profile's rows. Accounts still under it are erased with everything in them.

    What it added but the admin never approved passes to ``heir_id``, who received its
    accounts, or is erased when there is no heir. What the family shares stays.
    """
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    row = session.get_one(_ProfileRow, profile_id)
    account_ids = _erase_accounts(session, profile_id)
    item_ids = _settle_items(session, profile_id, heir_id)
    _erase_notices(session, profile_id, row.name, item_ids)
    _erase_values(session, [profile_id, *account_ids])
    session.delete(row)


def _erase_accounts(session: Session, profile_id: str) -> list[str]:
    from sqlalchemy import delete, select

    from penzo._db._vault_migrations._tables._category_tables import _RuleRow
    from penzo._db._vault_migrations._tables._currency_tables import _AccountCurrencyRow
    from penzo._db._vault_migrations._tables._ledger_tables import (
        _AccountRow,
        _ImportBatchRow,
        _StatementRow,
        _TxnLineRow,
        _TxnRow,
    )
    from penzo._db._vault_migrations._tables._link_tables import _PairedRow
    from penzo._db._vault_migrations._tables._passwords import _PasswordRow
    from penzo.accounts._changes._removal import _forget_links

    found = select(_AccountRow.id).where(_AccountRow.profile_id == profile_id)
    ids = list(session.scalars(found))
    if not ids:
        return ids
    _forget_links(session, ids)
    transactions = select(_TxnRow.id).where(_TxnRow.account_id.in_(ids))
    transfers = select(_TxnRow.transfer_id).where(
        _TxnRow.account_id.in_(ids), _TxnRow.transfer_id.is_not(None)
    )
    session.execute(delete(_PairedRow).where(_PairedRow.transfer_id.in_(transfers)))
    session.execute(delete(_TxnLineRow).where(_TxnLineRow.txn_id.in_(transactions)))
    for table in (
        _TxnRow,
        _StatementRow,
        _ImportBatchRow,
        _AccountCurrencyRow,
        _PasswordRow,
        _RuleRow,
    ):
        session.execute(delete(table).where(table.account_id.in_(ids)))
    session.execute(delete(_AccountRow).where(_AccountRow.id.in_(ids)))
    return ids


def _settle_items(session: Session, profile_id: str, heir_id: str | None) -> list[str]:
    """Pass on or erase the categories, merchants, rules and banks only this profile used."""
    from sqlalchemy import delete, select, update

    from penzo._db._vault_migrations._tables._category_tables import (
        _CategoryRow,
        _LearnedRow,
        _MerchantRow,
        _RuleRow,
    )
    from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    tables: tuple[Any, ...] = (_RuleRow, _MerchantRow, _CategoryRow, _InstitutionRow)
    ids: list[str] = []
    for table in tables:
        ids += session.scalars(select(table.id).where(table.owner_id == profile_id))
    if heir_id is not None:
        for table in tables:
            session.execute(
                update(table).where(table.owner_id == profile_id).values(owner_id=heir_id)
            )
        return ids
    categories = list(
        session.scalars(select(_CategoryRow.id).where(_CategoryRow.owner_id == profile_id))
    )
    session.execute(
        update(_TxnLineRow)
        .where(_TxnLineRow.category_id.in_(categories))
        .values(category_id=None, reason=None)
    )
    session.execute(
        update(_MerchantRow)
        .where(_MerchantRow.category_id.in_(categories))
        .values(category_id=None)
    )
    for table in (_LearnedRow, _RuleRow):
        session.execute(delete(table).where(table.category_id.in_(categories)))
    for table in tables:
        session.execute(delete(table).where(table.owner_id == profile_id))
    return ids


def _erase_notices(session: Session, profile_id: str, name: str, item_ids: list[str]) -> None:
    """Delete the profile's notifications, and others' that are about it or name it."""
    import re

    from sqlalchemy import delete, or_, select

    from penzo._db._vault_migrations._tables._notification_tables import _NotificationRow

    named = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)")
    rows = session.execute(
        select(_NotificationRow.id, _NotificationRow.title, _NotificationRow.text)
    )
    naming = [
        row.id for row in rows if any(named.search(each or "") for each in (row.title, row.text))
    ]
    session.execute(
        delete(_NotificationRow).where(
            or_(
                _NotificationRow.recipient_id == profile_id,
                _NotificationRow.subject_key.in_([profile_id, *item_ids]),
                _NotificationRow.id.in_(naming),
            )
        )
    )


def _erase_values(session: Session, ids: list[str]) -> None:
    """Delete the settings, Penzo's and add-ons', kept under these profile or account ids."""
    from sqlalchemy import delete, or_

    from penzo._db._vault_migrations._tables._currency_tables import _AddonDataRow
    from penzo._db._vault_migrations._tables._vault_tables import _MetaRow

    # Keys end ":<id>", with or without the hyphens.
    endings = [f":{form}" for each in ids for form in (each, each.replace("-", ""))]
    for table in (_MetaRow, _AddonDataRow):
        session.execute(delete(table).where(or_(*(table.key.endswith(end) for end in endings))))


def _compact(family: FamilySession) -> None:
    """Rewrite the family database so nothing erased is left in its free space."""
    with family._engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.exec_driver_sql("VACUUM")


def _erase_removed(family: FamilySession) -> None:
    """Erase the profiles removed before removal erased them."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow
    from penzo.statements._keep import _discard_unused

    with family._sessions().begin() as session:
        found = select(_ProfileRow.id).where(_ProfileRow.deleted_at.is_not(None))
        removed = list(session.scalars(found))
        for profile_id in removed:
            _erase(session, profile_id)
    if removed:
        _discard_unused(family)
        _compact(family)
