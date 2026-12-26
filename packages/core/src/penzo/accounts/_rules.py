"""Cleaning account details, and which types share a plan limit."""

from __future__ import annotations

__all__: list[str] = []

# Types always held with an institution, in a country whose rules apply, so neither is guessed.
_HELD = ("current", "savings", "credit", "wallet")

# Savings, cash, wallet and other accounts share one limit.
_GROUPS = {
    "current": ("current",),
    "savings": ("savings", "cash", "wallet", "other"),
    "credit": ("credit",),
}
_GROUP_NAMES = {
    "current": "current",
    "savings": "savings or other",
    "credit": "credit card or finance",
}


def _require_institution(account_type: str, institution: str | None) -> None:
    """Refuse an account that must be held with an institution but has none."""
    from ._errors import AccountError

    if account_type in _HELD and not institution:
        raise AccountError("A bank or company is required for this type of account.")


def _group_of(account_type: str) -> str:
    """Return the limit group an account type belongs to."""
    return next(group for group, types in _GROUPS.items() if account_type in types)


def _clean_text(value: object, label: str) -> str:
    """Clean a nickname or institution by the same rules as a family name."""
    from penzo.family._errors import FamilyError
    from penzo.family._validate import _clean_name

    from ._errors import AccountError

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
    from ._errors import AccountError
    from ._model import AccountType

    try:
        return AccountType(str(value)).value
    except ValueError:
        allowed = ", ".join(choice.value for choice in AccountType)
        raise AccountError(f"Type must be one of: {allowed}.") from None


def _check_country(value: object) -> str:
    """Return a known ISO country code."""
    from penzo.countries import Country

    from ._errors import AccountError

    try:
        return Country(str(value).strip().upper()).value
    except ValueError:
        raise AccountError("Country must be a two letter ISO code, such as GB.") from None


def _check_currency(value: object) -> str:
    """Return a known ISO currency code."""
    from penzo.money import MoneyError
    from penzo.money._currency import _exponent

    from ._errors import AccountError

    code = value.strip().upper() if isinstance(value, str) else ""
    try:
        _exponent(code)
    except MoneyError as error:
        raise AccountError(str(error)) from None
    return code
