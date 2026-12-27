"""The numbers that match a statement to an account.

They are private: no error message here repeats what was typed, and full card numbers are refused.
"""

from __future__ import annotations

import re

__all__: list[str] = []

_IDENTIFIERS = (
    "account_number",
    "sort_code",
    "ifsc",
    "routing_number",
    "card_ending",
    "email",
)
_BANK_NUMBERS = ("account_number", "sort_code", "ifsc", "routing_number")

# Which identifiers each account type may hold.
_ALLOWED = {
    "current": _BANK_NUMBERS,
    "savings": _BANK_NUMBERS,
    "credit": ("account_number", "card_ending"),
    "cash": (),
    "wallet": ("email",),
    "other": ("account_number",),
}


def _clean_identifier(field: str, value: object) -> str | None:
    """Return the stored form of one identifier, None when it is blank."""
    from .._config import _IDENTIFIERS_FILE, _load_table
    from ._errors import AccountError
    from ._identifier_rules import _is_aba

    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    rule = _load_table(_IDENTIFIERS_FILE, "identifiers")[field]
    text = value.strip() if isinstance(value, str) else ""
    if field != "email":
        text = re.sub(r"[ -]", "", text).upper()
    valid = len(text) <= 254 and re.fullmatch(rule["pattern"], text)
    if not valid or (rule.get("checksum") == "aba" and not _is_aba(text)):
        raise AccountError(rule["message"])
    return text


def _check_allowed(account_type: str, country: str, values: dict[str, str | None]) -> None:
    """Refuse numbers the type or country does not use, or that break the country's rules."""
    from .._config import _IDENTIFIERS_FILE, _load_table
    from ._errors import AccountError

    extra = [f for f, value in values.items() if value and f not in _ALLOWED[account_type]]
    if extra:
        names = ", ".join(extra)
        raise AccountError(f"A {account_type} account cannot have: {names}.")
    rules = _load_table(_IDENTIFIERS_FILE, "identifiers")
    foreign = [
        f for f, value in values.items() if value and rules[f].get("country", country) != country
    ]
    if foreign:
        names = ", ".join(foreign)
        raise AccountError(f"An account in {country} cannot have: {names}.")
    number = values.get("account_number")
    if account_type == "credit" and number and _is_card_number(number):
        raise AccountError("Do not store a full card number. Use card_ending.")
    narrower = _load_table(_IDENTIFIERS_FILE, "types").get(account_type, {})
    for field, rule in narrower.items():
        value = values.get(field)
        if value and not re.fullmatch(rule["pattern"], value):
            raise AccountError(rule["message"])
    if account_type in ("current", "savings") and number:
        _check_account_number(number, country)


def _check_account_number(number: str, country: str) -> None:
    """Refuse a bank account number that does not fit its country."""
    from .._config import _IDENTIFIERS_FILE, _load_table
    from ._errors import AccountError
    from ._identifier_rules import _is_iban

    rule = _load_table(_IDENTIFIERS_FILE, "countries").get(country)
    if rule is None:
        return
    if "pattern" in rule and re.fullmatch(rule["pattern"], number):
        return
    if "iban" in rule and _is_iban(number, country, rule["iban"]):
        return
    raise AccountError(rule["message"])


def _is_card_number(number: str) -> bool:
    """Return whether digits have the length and checksum of a payment card number."""
    if not (13 <= len(number) <= 19 and number.isdecimal()):
        return False
    digits = [int(digit) for digit in reversed(number)]
    doubled = [sum(divmod(digit * 2, 10)) for digit in digits[1::2]]
    return (sum(digits[0::2]) + sum(doubled)) % 10 == 0
