"""The identifier rules of the data file, and the checksums they name."""

from __future__ import annotations

from typing import Any

__all__: list[str] = []

_FILE = "identifiers.penzo.toml"


def identifier_rules() -> dict[str, dict[str, dict[str, Any]]]:
    """Return the rules for account identifiers, for a screen to check them while typing.

    ``identifiers`` maps each identifier to its rule, and ``countries`` maps a country code to
    the rule for account numbers of its current and savings accounts. ``types`` maps an account
    type to its tighter rules.
    """
    from copy import deepcopy

    from .._config._loader import _load_table

    tables = ("identifiers", "countries", "types")
    return {table: deepcopy(_load_table(_FILE, table)) for table in tables}


def _is_aba(number: str) -> bool:
    """Return whether nine digits have a correct US routing number checksum."""
    return (
        sum(int(digit) * weight for digit, weight in zip(number, (3, 7, 1) * 3, strict=False)) % 10
        == 0
    )


def _is_iban(number: str, country: str, length: int) -> bool:
    """Return whether a number is an IBAN of this country with a correct checksum."""
    if len(number) != length or not (number.startswith(country) and number[2:4].isdecimal()):
        return False
    if not (number.isascii() and number.isalnum()):
        return False
    moved = number[4:] + number[:4]
    return int("".join(str(int(char, 36)) for char in moved)) % 97 == 1
