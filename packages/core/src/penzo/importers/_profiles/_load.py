"""Reading and checking the bank profiles: bundled, and downloaded from the feed."""

from __future__ import annotations

from functools import cache
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from pathlib import Path

    from .._model import ColumnMapping

__all__: list[str] = []


class _Profile(NamedTuple):
    country: str
    banks: frozenset[str]
    account_types: frozenset[str]
    header: tuple[str, ...]
    mapping: ColumnMapping
    # For a file with no heading row, what some columns always hold, by position.
    fixed: tuple[tuple[int, str], ...] | None = None
    file_type: str = "csv"


@cache
def _schema() -> dict[str, Any]:
    """Return what a profile file may hold, read once."""
    from ..._config import _IMPORTERS_FILE, _load_table

    return _load_table(_IMPORTERS_FILE, "profiles")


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

    schema = _schema()
    keys, optional = set(schema["profile_keys"]), set(schema["optional_keys"])
    required, allowed = keys - optional, keys | optional
    if not required <= entry.keys() <= allowed:
        raise ValueError("A profile has missing or unknown keys.")
    header, columns = entry["header"], entry["columns"]
    if not (_texts(header) and _texts(entry["account_types"])):
        raise ValueError("A profile's header and account types are lists of text.")
    known = set(schema["column_keys"])
    if not ({"date", "description"} <= columns.keys() <= known):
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
    file_type = entry.get("file_type", "csv")
    if file_type not in ("csv", "pdf"):
        raise ValueError("A profile reads either a csv or a pdf file.")
    mapping = ColumnMapping(
        **columns,
        date_format=str(entry["date_format"]),
        decimal=str(entry.get("decimal", ".")),
        credit_values=tuple(credit_values),
        # A PDF often prints a day's date once, above all its rows.
        fill_dates=entry.get("fill_dates") is True or file_type == "pdf",
    )
    types = frozenset(entry["account_types"])
    fixed = _fixed(header, entry)
    return _Profile(country, banks, types, tuple(header), mapping, fixed, file_type)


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


def _parse(profile_id: str, data: bytes) -> list[_Profile]:
    """Read the profile file with the ID ``country/name``.

    Raises:
        ValueError: If it does not follow the schema.
    """
    import tomllib

    content = tomllib.loads(data.decode("utf-8"))
    schema = _schema()
    known = content.keys() == set(schema["file_keys"]) and content["schema"] == schema["schema"]
    if not (known and _texts(content["banks"])):
        raise ValueError(f"{profile_id} does not follow the profile schema.")
    banks = frozenset(map(_bank_key, content["banks"]))
    country = profile_id.partition("/")[0].upper()
    return [_profile(country, banks, entry) for entry in content["profile"]]


def _check(profile_id: str, data: bytes) -> None:
    """Check a profile file before it is installed."""
    _parse(profile_id, data)


def _added_profiles(entries: list[dict[str, Any]]) -> list[_Profile]:
    """Read the profiles add-ons give. A file that does not follow the schema is left out."""
    import logging

    found: list[_Profile] = []
    for entry in entries:
        try:
            found += _parse(str(entry["id"]), str(entry["content"]).encode("utf-8"))
        except (KeyError, TypeError, ValueError):
            logging.getLogger(__name__).warning("An add-on's bank profile could not be read.")
    return found


def _data_dir() -> Path:
    from pathlib import Path

    return Path(__file__).parent / "data"


def _bundled(profile_id: str) -> bytes | None:
    """Return the bundled file with the ID, or None."""
    from penzo._config._sources import _read_file

    return _read_file(_data_dir() / f"{profile_id}.toml")


# Profile files from the signed feed, by ID. They take the place of the bundled ones.
_downloaded: dict[str, bytes] = {}


def _use_downloaded(files: dict[str, bytes]) -> None:
    """Use these verified files over the bundled ones from now on."""
    _downloaded.clear()
    _downloaded.update(files)
    _profiles.cache_clear()


def _current(profile_id: str) -> bytes | None:
    """Return the file in use for the ID, or None."""
    return _downloaded.get(profile_id) or _bundled(profile_id)


@cache
def _profiles() -> tuple[_Profile, ...]:
    """Return every profile in use, read once."""
    from penzo._config._sources import _toml_files

    folder = _data_dir()
    ids = {path.relative_to(folder).with_suffix("").as_posix() for path in _toml_files(folder)}
    return tuple(
        profile
        for profile_id in sorted(ids | _downloaded.keys())
        for profile in _parse(profile_id, _current(profile_id) or b"")
    )
