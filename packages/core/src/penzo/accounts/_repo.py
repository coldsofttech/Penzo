"""The accounts of the signed-in profile, and the family's for the admin."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ._changes._edit import _AccountEditing

if TYPE_CHECKING:
    from datetime import date

    from penzo.countries import Country
    from penzo.money import Currency

    from ._account_type_enum import AccountType
    from ._balances._trend import BalanceTrend
    from ._model import Account, TransferTarget
    from ._validation._details import AccountDetails

__all__ = ["Accounts"]


class Accounts(_AccountEditing):
    """The signed-in profile's accounts. Get it from ``FamilySession.accounts``.

    Only the admin can list other profiles' accounts, and nobody can change them. Privacy is
    enforced by Penzo, not by encryption: every profile's password opens the same database.
    """

    def create(
        self,
        name: str | AccountDetails,
        account_type: AccountType | str | None = None,
        currency: str | None = None,
        *,
        institution: str | None = None,
        country: Country | str | None = None,
    ) -> Account:
        """Add a private account.

        Pass either an ``AccountDetails``, such as ``CurrentAccount``, or the details themselves.

        Args:
            name: The nickname, or an ``AccountDetails`` holding every detail.
            account_type: One of the ``AccountType`` values.
            currency: The main currency, as an ISO code.
            institution: Who holds or lends the money. Required for current, savings, credit
                and wallet accounts.
            country: One of the ``Country`` codes. Required for current, savings, credit
                and wallet accounts; otherwise defaults to the profile's tax region.

        Raises:
            TypeError: If details are both passed in an ``AccountDetails`` and alongside it.
            AccountError: If a detail is not allowed.
            AccountLimitError: If the plan allows no more accounts of this type.
            InstitutionLimitError: If the institution needs a higher plan.
            ReadOnlyAccountError: If the plan makes the family or profile read-only.
        """
        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow
        from penzo.data._helpers import new_id, utc_now
        from penzo.institutions._custom._plan import _check_unlocked, _locked_names
        from penzo.profiles import ProfileNotFoundError

        from ._balances._balance import _check_opening
        from ._errors import AccountError
        from ._validation._details import AccountDetails
        from ._validation._identifiers import _check_allowed, _clean_identifier, _identifiers
        from ._validation._rules import (
            _check_country,
            _check_currency,
            _check_type,
            _clean_institution,
            _clean_text,
            _group_of,
            _is_held,
            _require_institution,
        )

        if isinstance(name, AccountDetails):
            if (account_type, currency, institution, country) != (None, None, None, None):
                raise TypeError("Pass the details in the object or as arguments, not both.")
            details = name
        else:
            # A missing type or currency is refused below, with a message that names it.
            details = AccountDetails(
                name,
                cast("AccountType | str", account_type),
                cast("Currency | str", currency),
                institution,
                country=country,
            )
        row = _AccountRow(
            id=new_id(),
            created_at=utc_now(),
            profile_id=self._family.profile_id,
            name=_clean_text(details.name, "Name"),
            institution=_clean_institution(details.institution),
            type=_check_type(details.account_type),
            currency=_check_currency(details.currency),
        )
        _require_institution(row.type, row.institution)
        _check_unlocked(row.institution, _locked_names(self._family))
        home = details.country
        if home is None:
            if _is_held(row.type):
                raise AccountError("Country is required for this type of account.")
            profile = self._family.profiles.get(self._family.profile_id)
            if profile is None:
                raise ProfileNotFoundError("Your profile no longer exists.")
            home = profile.tax_region.country
        row.country = _check_country(home)
        row.opening_minor, row.opening_date = _check_opening(
            details.opening_balance_minor, details.opening_date
        )
        numbers = {f: _clean_identifier(f, getattr(details, f)) for f in _identifiers()}
        _check_allowed(row.type, row.country, numbers)
        for field, value in numbers.items():
            setattr(row, field, value)
        group = _group_of(row.type)
        limit = self._limit(group)
        with self._write() as session:
            session.add(row)
            self._claim_slot(session, group, limit)
        return self._to_accounts([row])[0]

    def get(self, account_id: str) -> Account:
        """Return one account.

        Raises:
            AccountNotFoundError: If the profile has no such account.
        """
        with self._family._sessions()() as session:
            row = self._row(session, account_id)
        return self._to_accounts([row])[0]

    def list(self, *, include_closed: bool = False, everyone: bool = False) -> list[Account]:
        """Return the accounts, oldest first.

        Args:
            include_closed: Also return closed accounts.
            everyone: Return every profile's accounts, not only your own. Admin only.

        Raises:
            NotAllowedError: If ``everyone`` is asked for by someone other than the admin.
        """
        from sqlalchemy import select

        from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow

        query = select(_AccountRow).where(_AccountRow.deleted_at.is_(None))
        if everyone:
            self._family.require_admin()
        else:
            query = query.where(_AccountRow.profile_id == self._family.profile_id)
        if not include_closed:
            query = query.where(_AccountRow.closed_at.is_(None))
        with self._family._sessions()() as session:
            rows = list(session.scalars(query.order_by(_AccountRow.created_at, _AccountRow.id)))
        return self._to_accounts(rows)

    def balance_trend(
        self, *, date_from: date | None = None, date_to: date | None = None, everyone: bool = False
    ) -> tuple[BalanceTrend, ...]:
        """Return how open balances moved over a period. Pro, else ``AccountLimitError``."""
        from ._balances._trend import _trends

        return _trends(self._family, date_from, date_to, everyone)

    def transfer_targets(self) -> tuple[TransferTarget, ...]:
        """Return other profiles' accounts to transfer to. None unless the admin allows it."""
        from ._targets import _targets

        return _targets(self._family)

    def has_free_slot(self, account_type: AccountType | str) -> bool:
        """Return whether the plan allows another open account of a type."""
        from ._validation._rules import _check_type, _group_of

        group = _group_of(_check_type(account_type))
        limit = self._limit(group)
        if limit is None:
            return True
        with self._family._sessions()() as session:
            return len(self._active_ids(session, group)) < limit

    def count_for(self, profile_id: str) -> int:
        """Return how many accounts another profile has, without any details. Admin only.

        Use it before removing a profile, to ask what to do with them.
        """
        from penzo.data._helpers import parse_id

        from ._changes._removal import _count

        self._family.require_admin()
        with self._family._sessions()() as session:
            return _count(session, parse_id(profile_id))
