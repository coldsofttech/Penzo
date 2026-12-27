"""Reading and checking the bundled bank profiles."""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from pathlib import Path

    from .._model import ColumnMapping

__all__: list[str] = []

_SCHEMA = 1
_FILE_KEYS = {"schema", "banks", "min_penzo", "profile"}
_PROFILE_KEYS = {"account_types", "header", "date_format", "decimal", "columns"}
_OPTIONAL_KEYS = {"decimal", "credit_values", "fill_dates", "headerless", "fixed"}
_COLUMN_KEYS = {
    "date",
    "description",
    "amount",
    "debit",
    "credit",
    "balance",
    "transaction_id",
    "flag",
}


class _Profile(NamedTuple):
    country: str
    banks: frozenset[str]
    account_types: frozenset[str]
    header: tuple[str, ...]
    mapping: ColumnMapping
    # For a file with no heading row, what some columns always hold, by position.
    fixed: tuple[tuple[int, str], ...] | None = None


def _bank_key(name: str) -> str:
    """Return a bank's name as compared, so ``Capital One`` is ``capitalone``."""
    return "".join(char for char in name.casefold() if char.isalnum())


def _texts(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(v, str) for v in value)


def _profile(country: str, banks: frozenset[str], entry: dict[str, Any]) -> _Profile:
    """Check one profile of a file and build it.

    Raises:
        ValueError: If it does not follow the schema.
    """
    from .._model import ColumnMapping

    required, allowed = _PROFILE_KEYS - _OPTIONAL_KEYS, _PROFILE_KEYS | _OPTIONAL_KEYS
    if not required <= entry.keys() <= allowed:
        raise ValueError("A profile has missing or unknown keys.")
    header, columns = entry["header"], entry["columns"]
    if not (_texts(header) and _texts(entry["account_types"])):
        raise ValueError("A profile's header and account types are lists of text.")
    if not columns.keys() <= _COLUMN_KEYS or not {"date", "description"} <= columns.keys():
        raise ValueError("A profile has missing or unknown columns.")
    if not set(columns.values()) <= set(header):
        raise ValueError("A profile maps a column that its header does not have.")
    split = "debit" in columns or "credit" in columns
    if split == ("amount" in columns):
        raise ValueError("A profile has either an amount, or debit and credit columns.")
    credit_values = entry.get("credit_values", [])
    if ("flag" in columns) != _texts(credit_values) or (split and "flag" in columns):
        raise ValueError(
            "A profile's flag column goes with an amount and the values that mean money in."
        )
    mapping = ColumnMapping(
        **columns,
        date_format=str(entry["date_format"]),
        decimal=str(entry.get("decimal", ".")),
        credit_values=tuple(credit_values),
        fill_dates=entry.get("fill_dates") is True,
    )
    types = frozenset(entry["account_types"])
    fixed = _fixed(header, entry)
    return _Profile(country, banks, types, tuple(header), mapping, fixed)


def _fixed(header: list[str], entry: dict[str, Any]) -> tuple[tuple[int, str], ...] | None:
    """Return what a file with no heading row always holds, or None when it has headings.

    Raises:
        ValueError: If a profile with no heading row has nothing to be recognised by.
    """
    fixed = entry.get("fixed", {})
    if not entry.get("headerless"):
        if fixed:
            raise ValueError("Only a profile with no heading row has fixed values.")
        return None
    if not fixed or not set(fixed) <= set(header):
        raise ValueError("A profile with no heading row needs fixed values to be found by.")
    return tuple((header.index(name), str(value)) for name, value in fixed.items())


def _file(path: Path) -> list[_Profile]:
    import tomllib

    with path.open("rb") as file:
        data = tomllib.load(file)
    if data.keys() != _FILE_KEYS or data["schema"] != _SCHEMA or not _texts(data["banks"]):
        raise ValueError(f"{path.name} does not follow the profile schema.")
    banks = frozenset(map(_bank_key, data["banks"]))
    return [_profile(path.parent.name.upper(), banks, entry) for entry in data["profile"]]


@cache
def _profiles() -> tuple[_Profile, ...]:
    """Return every bundled profile, read once."""
    from pathlib import Path

    files = sorted((Path(__file__).parent / "data").glob("*/*.toml"))
    return tuple(profile for path in files for profile in _file(path))
