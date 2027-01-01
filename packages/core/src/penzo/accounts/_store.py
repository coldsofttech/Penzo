"""Base of ``Accounts``: the owner's rows, the plan limits and read-only rules."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

    from sqlalchemy.orm import Session

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
    from penzo.families import FamilySession

    from ._model import Account

__all__: list[str] = []


class _AccountStore:
    """Changes are limited to the signed-in profile's accounts. Only the admin can list others'."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @contextmanager
    def _write(self) -> Generator[Session]:
        """Open a transaction for a change.

        Raises:
            ReadOnlyAccountError: If the plan makes the family or the profile read-only.
        """
        from ._errors import ReadOnlyAccountError

        if self._family.profiles.is_read_only(self._family.profile_id):
            raise ReadOnlyAccountError("This profile is read-only on the current plan.")
        with self._family._sessions().begin() as session:
            yield session

    def _row(self, session: Session, account_id: str) -> _AccountRow:
        """Return one of the signed-in profile's accounts that has not been deleted."""
        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
        from penzo.data._helpers import parse_id

        from ._errors import AccountNotFoundError

        row = session.get(_AccountRow, parse_id(account_id))
        if row is None or row.deleted_at is not None or row.profile_id != self._family.profile_id:
            raise AccountNotFoundError("Account not found.")
        return row

    def _limit(self, group: str, profile_id: str | None = None) -> int | None:
        """Return the plan's limit for a profile, by default the signed-in one. None is no limit."""
        from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

        with self._family._sessions()() as session:
            profile = session.get_one(_ProfileRow, profile_id or self._family.profile_id)
        return self._family._families._account_limit(group, profile.type)

    def _active_ids(self, session: Session, group: str, profile_id: str | None = None) -> list[str]:
        """Return the profile's open accounts in a group, longest held first."""
        from sqlalchemy import func, select

        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

        from ._validation._rules import _types_in

        query = (
            select(_AccountRow.id)
            .where(
                _AccountRow.profile_id == (profile_id or self._family.profile_id),
                _AccountRow.type.in_(_types_in(group)),
                _AccountRow.closed_at.is_(None),
                _AccountRow.deleted_at.is_(None),
            )
            .order_by(func.coalesce(_AccountRow.held_since, _AccountRow.created_at), _AccountRow.id)
        )
        return list(session.scalars(query))

    def _claim_slot(self, session: Session, group: str, limit: int | None) -> None:
        """Refuse a change that leaves more open accounts in a group than the plan allows."""
        from ._errors import AccountLimitError
        from ._validation._rules import _groups

        session.flush()
        if limit is not None and len(self._active_ids(session, group)) > limit:
            raise AccountLimitError(
                f"Free allows {limit} {_groups()[group]['name']} accounts for this profile; "
                "Pro allows more."
            )

    def _to_accounts(self, rows: list[_AccountRow]) -> list[Account]:
        """Convert rows, marking those beyond the plan's limits as read-only."""
        from penzo.countries import Country

        from ._account_type_enum import AccountType
        from ._balances._balance import _balances, _other_balances
        from ._model import Account
        from ._validation._identifiers import _identifiers
        from ._validation._rules import _group_of, _groups

        read_only_profiles: set[str] = set()
        limits: dict[str, dict[str, int | None]] = {}
        for owner in {row.profile_id for row in rows}:
            if self._family.profiles.is_read_only(owner):
                read_only_profiles.add(owner)
            limits[owner] = {group: self._limit(group, owner) for group in _groups()}
        with self._family._sessions()() as session:
            balances, nets = _balances(session, [row.id for row in rows])
            others = _other_balances(session, [row.id for row in rows])
            writable = {
                account_id
                for owner, groups in limits.items()
                for group, limit in groups.items()
                if limit is not None
                for account_id in self._active_ids(session, group, owner)[:limit]
            }

        def _read_only(row: _AccountRow) -> bool:
            unlimited = limits[row.profile_id][_group_of(row.type)] is None
            over = row.closed_at is None and not unlimited and row.id not in writable
            return row.profile_id in read_only_profiles or over

        return [
            Account(
                id=row.id,
                profile_id=row.profile_id,
                name=row.name,
                institution=row.institution,
                type=AccountType(row.type),
                currency=row.currency,
                country=Country(row.country),
                created_at=row.created_at,
                closed_at=row.closed_at,
                read_only=_read_only(row),
                opening_balance_minor=row.opening_minor,
                opening_date=row.opening_date,
                balance_minor=balances.get(row.id, (None, None))[0],
                balance_date=balances.get(row.id, (None, None))[1],
                net_minor=nets.get(row.id, (None, None))[0],
                net_date=nets.get(row.id, (None, None))[1],
                other_currencies=others.get(row.id, ()),
                **{name: getattr(row, name) for name in _identifiers()},
            )
            for row in rows
        ]
