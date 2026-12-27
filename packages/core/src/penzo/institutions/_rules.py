"""Cleaning a custom institution's details."""

from __future__ import annotations

__all__: list[str] = []


def _clean_institution_name(value: object) -> str:
    """Clean a name by the same rules as an account's institution."""
    from penzo.family._errors import FamilyError
    from penzo.family._validate import _clean_name

    from ._errors import InstitutionError

    try:
        return _clean_name(value)
    except FamilyError as error:
        raise InstitutionError(str(error).replace("Name", "Institution", 1)) from None


def _check_kind(value: object) -> str:
    """Return the stored form of an institution kind."""
    from ._errors import InstitutionError
    from ._institution import InstitutionKind

    try:
        return InstitutionKind(str(value)).value
    except ValueError:
        allowed = ", ".join(kind.value for kind in InstitutionKind)
        raise InstitutionError(f"Kind must be one of: {allowed}.") from None


def _check_country(value: object) -> str | None:
    """Return the stored form of a country. It is optional."""
    from penzo.countries import Country

    from ._errors import InstitutionError

    if value is None or value == "":
        return None
    try:
        return Country(str(value).strip().upper()).value
    except ValueError:
        raise InstitutionError("Country must be a two letter ISO code, such as GB.") from None
