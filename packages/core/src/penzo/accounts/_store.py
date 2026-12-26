"""Base of ``Accounts``: the owner's rows, the plan limits and read-only rules."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from sqlalchemy.orm import Session

    from penzo._db._ledger_tables import _AccountRow
    from penzo.family._session import FamilySession

    from ._model import Account

__all__: list[str] = []


class _AccountStore:
    """Every query is limited to the signed-in profile, so accounts stay private."""

    def __init__(self, family: FamilySession) -> None:
        self._family = family

    @contextmanager
    def _write(self) -> Iterator[Session]:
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
        from penzo._db._ledger_tables import _AccountRow
        from penzo.data import parse_id

        from ._errors import AccountNotFoundError

        row = session.get(_AccountRow, parse_id(account_id))
        if row is None or row.deleted_at is not None or row.profile_id != self._family.profile_id:
            raise AccountNotFoundError("Account not found.")
        return row

    def _limit(self, group: str) -> int | None:
        """Return the plan's limit for the signed-in profile, None for no limit."""
        from penzo.profiles._table import _ProfileRow

        with self._family._sessions()() as session:
            profile = session.get_one(_ProfileRow, self._family.profile_id)
        return self._family._families._account_limit(group, profile.type)

    def _active_ids(self, session: Session, group: str) -> list[str]:
        """Return the profile's open accounts in a group, longest held first."""
        from sqlalchemy import func, select

        from penzo._db._ledger_tables import _AccountRow

        from ._rules import _GROUPS

        query = (
            select(_AccountRow.id)
            .where(
                _AccountRow.profile_id == self._family.profile_id,
                _AccountRow.type.in_(_GROUPS[group]),
                _AccountRow.closed_at.is_(None),
                _AccountRow.deleted_at.is_(None),
            )
            .order_by(func.coalesce(_AccountRow.held_since, _AccountRow.created_at), _AccountRow.id)
        )
        return list(session.scalars(query))

    def _claim_slot(self, session: Session, group: str, limit: int | None) -> None:
        """Refuse a change that leaves more open accounts in a group than the plan allows."""
        from ._errors import AccountLimitError
        from ._rules import _GROUP_NAMES

        session.flush()
        if limit is not None and len(self._active_ids(session, group)) > limit:
            raise AccountLimitError(
                f"Free allows {limit} {_GROUP_NAMES[group]} accounts for this profile; "
                "Pro allows more."
            )

    def _to_accounts(self, rows: list[_AccountRow]) -> list[Account]:
        """Convert rows, marking those beyond the plan's limits as read-only."""
        from penzo.countries import Country

        from ._identifiers import _IDENTIFIERS
        from ._model import Account, AccountType
        from ._rules import _GROUPS, _group_of

        profile_read_only = self._family.profiles.is_read_only(self._family.profile_id)
        limits = {group: self._limit(group) for group in _GROUPS}
        with self._family._sessions()() as session:
            writable = {
                account_id
                for group, limit in limits.items()
                if limit is not None
                for account_id in self._active_ids(session, group)[:limit]
            }

        def _read_only(row: _AccountRow) -> bool:
            unlimited = limits[_group_of(row.type)] is None
            over = row.closed_at is None and not unlimited and row.id not in writable
            return profile_read_only or over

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
                **{name: getattr(row, name) for name in _IDENTIFIERS},
            )
            for row in rows
        ]
