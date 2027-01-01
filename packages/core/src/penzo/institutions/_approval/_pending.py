"""Names typed on accounts that the admin has yet to add, merge or dismiss."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .._custom._store import _InstitutionStore
from ._waiting import _added_row, _waiting_names

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from penzo.countries import Country
    from penzo.notifications._model import _Entry

    from .._institution import InstitutionKind
    from .._model import InstitutionInfo, PendingInstitution

__all__: list[str] = []


def _who(pending: PendingInstitution) -> list[str]:
    """The profiles using a name, with the reader first, as "you"."""
    others = [name for name in pending.profiles if name != pending.own_profile]
    return ["you", *others] if pending.own_profile else others


class _PendingInstitutions(_InstitutionStore):
    """The part of ``Institutions`` that reviews typed names. Admin only."""

    def pending(self) -> list[PendingInstitution]:
        """Return the typed names that are not listed or dismissed, newest first.

        Each says which profiles use it and in which countries, and nothing else about
        their accounts.
        """
        self._family.require_admin()
        with self._family._sessions()() as session:
            return self._pending(session)

    def approve(
        self,
        pending: str,
        name: str,
        kind: InstitutionKind | str,
        *,
        country: Country | str | None = None,
    ) -> InstitutionInfo:
        """Add a pending name to the list, as ``name``. Accounts using it follow.

        Raises:
            InstitutionError: If the name is not pending or a detail is not allowed.
            DuplicateInstitutionError: If an institution already has this name.
            InstitutionLimitError: If the plan allows no more custom institutions.
        """
        from .._custom._plan import _custom_limit
        from .._custom._rules import _check_country, _check_kind, _clean_institution_name
        from .._errors import DuplicateInstitutionError

        limit = _custom_limit(self._family)
        with self._write() as session:
            typed = self._waiting(session, pending)
            added = _added_row(self._rows(session), typed)
            clean = _clean_institution_name(name)
            if clean.casefold() in self._names(session, excluding=added.id if added else None):
                raise DuplicateInstitutionError("A bank or company with this name already exists.")
            renamed = "" if clean == typed else f" as {clean}"
            self._settle(session, typed, "Approved", f"{typed} was approved{renamed}")
            checked_kind, checked_country = _check_kind(kind), _check_country(country)
            if added is None:
                row = self._new_row(clean, checked_kind, checked_country)
                self._add(session, row, limit)
            else:
                row = added
                row.name, row.kind, row.country = clean, checked_kind, checked_country
                row.owner_id = None
            self._move_accounts(session, typed, clean)
        return self._to_info(row)

    def merge(self, pending: str, into: str) -> None:
        """Point every account using a pending name at a listed institution.

        Raises:
            InstitutionError: If the name is not pending or ``into`` is not listed.
        """
        from penzo.data._helpers import utc_now

        from .._custom._plan import _check_unlocked, _locked_names
        from .._errors import InstitutionError

        locked = _locked_names(self._family)
        with self._write() as session:
            typed = self._waiting(session, pending)
            listed = self._names(session).get(into.strip().casefold())
            added = _added_row(self._rows(session), typed)
            if listed is None or _added_row(self._rows(session), listed) is not None:
                raise InstitutionError("Choose a listed bank or company.")
            _check_unlocked(listed, locked)
            self._settle(session, typed, f"Merged into {listed}", f"{typed} was merged")
            self._move_accounts(session, typed, listed)
            if added is not None:
                added.deleted_at = utc_now()

    def dismiss(self, pending: str) -> None:
        """Stop offering a pending name. Accounts keep it as typed text.

        Raises:
            InstitutionError: If the name is not pending.
        """
        from penzo._db._vault_migrations._tables._institution_tables import _DismissedNameRow

        with self._write() as session:
            typed = self._waiting(session, pending)
            self._settle(session, typed, "Dismissed", f"{typed} was dismissed")
            added = _added_row(self._rows(session), typed)
            if added is None:
                session.add(_DismissedNameRow(name_key=typed.casefold()))
            else:
                added.dismissed = True

    def _approval_entries(self, session: Session) -> list[_Entry] | None:
        """What the admin should be told is waiting; None for every other profile."""
        if not self._family.is_admin:
            return None
        from penzo.notifications._model import _Entry

        return [
            _Entry(
                subject_key=each.name.casefold(),
                title=f"{each.name} is waiting for approval",
                text=" \u00b7 ".join(
                    [
                        f"Added by {', '.join(_who(each))}",
                        ", ".join(country.full_name for country in each.countries),
                    ][: 2 if each.countries else 1]
                ),
                added_at=each.added_at,
            )
            for each in self._pending(session)
        ]

    def _settle(self, session: Session, name: str, outcome: str, title: str) -> None:
        """Close the admin's notification about a name, before the name stops waiting."""
        from penzo.notifications._kind_enum import NotificationKind
        from penzo.notifications._store import _resolve, _sync

        admin, kind = self._family.profile_id, NotificationKind.APPROVAL
        # Made first if it was never read, so the history still has it.
        _sync(session, admin, kind, self._approval_entries(session) or [])
        session.flush()
        _resolve(session, admin, kind, name.casefold(), outcome, title)

    def _waiting(self, session: Session, name: str) -> str:
        from .._errors import InstitutionError

        wanted = name.strip().casefold()
        for each in self._pending(session):
            if each.name.casefold() == wanted:
                return each.name
        raise InstitutionError("This name is not waiting for approval.")

    def _pending(self, session: Session) -> list[PendingInstitution]:
        return _waiting_names(session, self._family, self._rows(session), self._names(session))
