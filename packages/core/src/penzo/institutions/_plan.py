"""What the plan adds to and allows of institutions."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from penzo.family._session import FamilySession

    from ._model import InstitutionInfo

__all__: list[str] = []


def _custom_limit(family: FamilySession) -> int | None:
    """Return how many custom institutions the family may have. None is no limit."""
    return family._families._custom_institution_limit()


def _added(family: FamilySession) -> list[tuple[InstitutionInfo, bool]]:
    """Return each add-on institution and whether it can be newly chosen.

    Entries that are not valid, or repeat a name, are left out.
    """
    from penzo.countries import Country

    from ._institution import Institution, InstitutionKind
    from ._model import InstitutionInfo

    seen = {member.value.casefold() for member in Institution}
    added = []
    for entry in family._families._addon_entries("institutions"):
        try:
            info = InstitutionInfo(
                name=str(entry["name"]),
                kind=InstitutionKind(entry["kind"]),
                countries=tuple(Country(code) for code in entry.get("countries", ())),
            )
        except (KeyError, TypeError, ValueError):
            continue
        if info.name.casefold() not in seen:
            seen.add(info.name.casefold())
            added.append((info, entry.get("available") is True))
    return added


def _locked_names(family: FamilySession) -> frozenset[str]:
    """Return the add-on institutions the plan does not allow choosing, casefolded."""
    return frozenset(info.name.casefold() for info, available in _added(family) if not available)


def _check_unlocked(name: str | None, locked: frozenset[str]) -> None:
    """Refuse a choice of an institution the plan leaves out."""
    if name and name.casefold() in locked:
        from ._errors import InstitutionLimitError

        raise InstitutionLimitError(f"{name} needs Pro.")
