"""Everything the family entered, as one zip of CSV or JSON files."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .._files._file import ExportFile

if TYPE_CHECKING:
    from penzo.families import FamilySession

__all__: list[str] = []

_FORMAT = 1
_FILE_FORMATS = ("csv", "json")


def _json(value: Any) -> str:
    import json

    # default=str writes dates and exact decimals as text.
    return json.dumps(value, default=str, ensure_ascii=False, indent=2)


def _flat(value: Any) -> Any:
    """Return a value as one CSV cell: lists and groups become JSON."""
    if value is None:
        return ""
    return _json(value) if isinstance(value, dict | list | tuple) else value


def _table(records: list[dict[str, Any]]) -> bytes:
    from .._files._csv import to_csv

    headers = list(records[0]) if records else []
    return to_csv(headers, ([_flat(record[name]) for name in headers] for record in records))


def full_export(family: FamilySession, file_format: str = "csv") -> ExportFile:
    """Return the zip holding everything the family entered, for the admin.

    Each kind of record with entries is one file, in ``file_format``: ``"csv"`` or ``"json"``.
    A kind with none has no file, only a count of 0 in ``manifest.json``. The
    original statements are under ``statements/``, listed by ``statement_files``. It is
    not encrypted. Sign-in details, passwords, deleted records and what Penzo ships
    with are left out.

    Raises:
        NotAllowedError: If the signed-in profile is not the admin.
        ValueError: If the file format is not one of the two.
    """
    family.require_admin()
    return _bundle(family, file_format, everyone=True)


def profile_export(family: FamilySession, file_format: str = "csv") -> ExportFile:
    """Return the zip holding what the signed-in profile entered, laid out like ``full_export``.

    It holds that profile alone: its details, accounts, transactions, statements, regular
    payments, and the banks, merchants, categories and rules only it uses.

    Raises:
        ValueError: If the file format is not one of the two.
    """
    return _bundle(family, file_format, everyone=False)


def _bundle(family: FamilySession, file_format: str, *, everyone: bool) -> ExportFile:
    import datetime as dt
    import io
    import logging
    import zipfile

    from penzo import __version__

    from ._records import _records
    from ._statements import _add_statements

    if file_format not in _FILE_FORMATS:
        raise ValueError("Export as csv or json.")
    now = dt.datetime.now(dt.UTC)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        # The files go in first, so the records only name those that could be read.
        statements, statement_files = _add_statements(archive, family, everyone)
        records = {
            **_records(family, statement_files, everyone),
            "statement_files": statements,
        }
        manifest = {
            "format_version": _FORMAT,
            "penzo_version": __version__,
            "exported_at": now.isoformat(timespec="seconds"),
            "counts": {name: len(found) for name, found in records.items()},
        }
        archive.writestr("manifest.json", _json(manifest))
        for name, found in records.items():
            if not found:
                continue
            content = _table(found) if file_format == "csv" else _json(found)
            archive.writestr(f"{name}.{file_format}", content)
    kind = "family" if everyone else "profile"
    logging.getLogger(__name__).info("Exported a %s as %s", kind, file_format)
    name = "penzo-export" if everyone else "penzo-my-data"
    return ExportFile(f"{name}-{now.date()}.zip", "application/zip", buffer.getvalue())
