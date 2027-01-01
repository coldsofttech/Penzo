"""The original statement files in the full export, and what each one belongs to."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from zipfile import ZipFile

    from penzo.families import FamilySession

__all__: list[str] = []

_NAME_LENGTH = 100
# Names Windows will not give a folder or file.
_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"{p}{n}" for p in ("COM", "LPT") for n in range(1, 10)}


def _safe(name: str, otherwise: str) -> str:
    """Return ``name`` as one harmless part of a path, so it cannot leave its folder."""
    import re

    kept = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")[-_NAME_LENGTH:].strip(" .")
    if not kept:
        return otherwise
    return f"_{kept}" if kept.split(".")[0].upper() in _RESERVED else kept


def _unique(path: str, taken: set[str]) -> str:
    """Return ``path``, numbered if a zip entry already has it on a case-blind disk."""
    from pathlib import PurePosixPath

    wanted = PurePosixPath(path)
    found, number = path, 1
    while found.casefold() in taken:
        number += 1
        found = str(wanted.with_name(f"{wanted.stem} ({number}){wanted.suffix}"))
    taken.add(found.casefold())
    return found


def _add_statements(
    archive: ZipFile, family: FamilySession, everyone: bool
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Write every kept file into the zip.

    Returns one record for each statement, and the file of each imported transaction by its id.
    A statement without a readable file has an empty ``file``.
    """
    import zipfile

    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow, _TxnRow
    from penzo.statements._keep import _read_kept

    accounts = family.accounts.list(include_closed=True, everyone=everyone)
    names = {each.id: each.name for each in accounts}
    with family._sessions()() as session:
        statements = session.scalars(
            select(_StatementRow)
            .where(_StatementRow.deleted_at.is_(None))
            .order_by(_StatementRow.period_start, _StatementRow.created_at, _StatementRow.id)
        ).all()
        live = _TxnRow.deleted_at.is_(None), _TxnRow.statement_id.is_not(None)
        counts = dict(
            session.execute(
                select(_TxnRow.statement_id, func.count(_TxnRow.id))
                .where(*live)
                .group_by(_TxnRow.statement_id)
            ).all()
        )
        query = select(_TxnRow.id, _TxnRow.statement_id).where(*live, _TxnRow.account_id.in_(names))
        imported = session.execute(query).all()

    paths: dict[str, str] = {}  # by the name the file is kept under
    files: dict[str, str] = {}  # by statement id
    taken: set[str] = set()
    records = []
    for row in statements:
        if row.account_id not in names:
            continue
        kept = row.original_ref
        if kept and kept not in paths:
            data = _read_kept(family, kept)
            if data is not None:
                period = f"{row.period_start} to {row.period_end}"
                folder = _safe(names[row.account_id], "account")
                file_name = _safe(row.file_name, "statement")
                paths[kept] = _unique(f"statements/{folder}/{period} {file_name}", taken)
                # PDFs are compressed already.
                packed = zipfile.ZIP_STORED if data.startswith(b"%PDF") else zipfile.ZIP_DEFLATED
                archive.writestr(paths[kept], data, compress_type=packed)
        files[row.id] = paths.get(kept or "", "")
        records.append(
            {
                "file": files[row.id],
                "account_name": names[row.account_id],
                "original_file_name": row.file_name,
                "file_sha256": row.file_sha256,
                "period_start": row.period_start,
                "period_end": row.period_end,
                "imported_at": row.created_at,
                "transactions": counts.get(row.id, 0),
            }
        )
    return records, {txn: files.get(str(statement), "") for txn, statement in imported}
