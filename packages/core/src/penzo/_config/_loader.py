"""Loads a table of a data file, and builds an enum from it."""

from __future__ import annotations

from enum import StrEnum
from functools import cache
from typing import Any, cast

__all__: list[str] = []


@cache
def _load_table(filename: str, table: str) -> dict[str, Any]:
    """Return one table of a data file of this folder, read once."""
    import tomllib
    from pathlib import Path

    from ._sources import _read_file

    content = _read_file(Path(__file__).parent / filename)
    if content is None:
        raise FileNotFoundError(filename)
    rows: dict[str, Any] = tomllib.loads(content.decode("utf-8"))[table]
    return rows


def _keyed_rows(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Key the rows of an array by their ``key``, else by their name.

    A row keyed by name is given a ``member`` if it has none.
    """
    import re

    keyed: dict[str, dict[str, Any]] = {}
    for row in rows:
        if "key" in row:
            keyed[row["key"]] = row
            continue
        words = row["name"].upper().replace("&", " AND ").replace("'", "")
        member = re.sub(r"[^A-Z0-9]+", "_", words).strip("_")
        keyed[row["name"]] = {"member": member, **row}
    return keyed


@cache
def _load_rows(filename: str, table: str) -> dict[str, Any]:
    """Return the rows of a table, or of an keyed array of tables."""
    rows: Any = _load_table(filename, table)
    return _keyed_rows(rows) if isinstance(rows, list) else rows


class _ConfigEnum(StrEnum):
    """An enum of the codes in a table. It has no members, so other enums can extend it."""

    @staticmethod
    def _source() -> tuple[str, str]:
        """Return the file and table of the enum. ``_config_enum`` provides it."""
        raise NotImplementedError

    def _row(self) -> dict[str, Any]:
        row: dict[str, Any] = _load_rows(*self._source())[self.value]
        return row

    @property
    def code(self) -> str:
        """The short form, which is the value itself."""
        return self.value

    @property
    def full_name(self) -> str:
        """The full form, such as ``Great British Pound``."""
        name: str = self._row()["name"]
        return name


def _load_array(filename: str, name: str) -> list[dict[str, Any]]:
    """Return one array of tables of a data file."""
    return cast("list[dict[str, Any]]", _load_table(filename, name))


def _config_enum(
    name: str,
    filename: str,
    table: str,
    *,
    module: str,
    base: type[_ConfigEnum] = _ConfigEnum,
    value: str | None = None,
) -> Any:
    """Return an enum with a member for each row of a table or array, in the order of the file.

    A member is named after its code in capitals, with ``_`` for ``-``, unless the row has a
    ``member``.

    Args:
        name: The name of the enum.
        filename: The data file.
        table: The table of the file.
        module: The module that holds the enum, so members can be pickled.
        base: A subclass of ``_ConfigEnum`` with more properties.
        value: The field of a row that is the member's value, in place of its code.
    """

    class _Bound(base):  # type: ignore[misc, valid-type]
        @staticmethod
        def _source() -> tuple[str, str]:
            return filename, table

    members = [
        (row.get("member", code.upper().replace("-", "_")), row[value] if value else code)
        for code, row in _load_rows(filename, table).items()
    ]
    return _Bound(name, members, module=module, qualname=name)
