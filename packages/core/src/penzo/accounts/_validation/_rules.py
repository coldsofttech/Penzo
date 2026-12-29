"""Cleaning account details, and which types share a plan limit."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []


def _type_row(account_type: str) -> dict[str, Any]:
    """Return the data of an account type."""
    from penzo._config import _ACCOUNTS_FILE, _load_table

    row: dict[str, Any] = _load_table(_ACCOUNTS_FILE, "types")[account_type]
    return row


def _is_held(account_type: str) -> bool:
    """Return whether an account of this type is always held with a bank or company."""
    held: bool = _type_row(account_type)["held"]
    return held


def _require_institution(account_type: str, institution: str | None) -> None:
    """Refuse an account that must be held with an institution but has none."""
    from .._errors import AccountError

    if _is_held(account_type) and not institution:
        raise AccountError("A bank or company is required for this type of account.")


def _group_of(account_type: str) -> str:
    """Return the limit group an account type belongs to."""
    group: str = _type_row(account_type)["group"]
    return group


def _groups() -> dict[str, Any]:
    """Return the data of the limit groups, by group."""
    from penzo._config import _ACCOUNTS_FILE, _load_table

    return _load_table(_ACCOUNTS_FILE, "groups")


def _types_in(group: str) -> list[str]:
    """Return the account types that share a group's limit."""
    from .._account_type_enum import AccountType

    return [kind.value for kind in AccountType if _group_of(kind) == group]


def _clean_text(value: object, label: str) -> str:
    """Clean a nickname or institution by the same rules as a family name."""
    from penzo.families import FamilyError
    from penzo.families._validate import _clean_name

    from .._errors import AccountError

    try:
        return _clean_name(value)
    except FamilyError as error:
        raise AccountError(str(error).replace("Name", label, 1)) from None


def _clean_institution(value: object) -> str | None:
    """Clean an institution name. It is optional, as cash has none."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    return _clean_text(value, "Bank or company")


def _check_type(value: object) -> str:
    """Return the stored form of an account type."""
    from .._account_type_enum import AccountType
    from .._errors import AccountError

    try:
        return AccountType(str(value)).value
    except ValueError:
        allowed = ", ".join(choice.value for choice in AccountType)
        raise AccountError(f"Type must be one of: {allowed}.") from None


def _check_country(value: object) -> str:
    """Return a known ISO country code."""
    from penzo.countries import Country

    from .._errors import AccountError

    try:
        return Country(str(value).strip().upper()).value
    except ValueError:
        raise AccountError("Country must be a two letter ISO code, such as GB.") from None


def _check_currency(value: object) -> str:
    """Return a known ISO currency code."""
    from penzo.money import MoneyError
    from penzo.money._currency import _exponent

    from .._errors import AccountError

    code = value.strip().upper() if isinstance(value, str) else ""
    try:
        _exponent(code)
    except MoneyError as error:
        raise AccountError(str(error)) from None
    return code
