"""Which statement files a family keeps: stored once each, and gone when nothing uses them."""

from __future__ import annotations

import threading
from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from penzo.families import FamilySession

__all__: list[str] = []

# A file is written just before its statement is saved, so clearing up must not run in between.
_LOCK = threading.RLock()


def _folder(family: FamilySession) -> Path:
    return family._families._folder / "statements" / str(family.family.id)


def _read_kept(family: FamilySession, name: str) -> bytes | None:
    """Return a kept file's original bytes, or None if it is missing or damaged."""
    from ._files import _read

    return _read(_folder(family), family._data_key, name)


def _in_use(family: FamilySession, sha256: str | None = None) -> set[str]:
    """Return the names of the files that statements still use, or only those of one content."""
    from sqlalchemy import select

    from penzo._db._vault_migrations._tables._ledger_tables import _StatementRow

    query = select(_StatementRow.original_ref).where(
        _StatementRow.original_ref.is_not(None), _StatementRow.deleted_at.is_(None)
    )
    if sha256 is not None:
        query = query.where(_StatementRow.file_sha256 == sha256)
    with family._sessions()() as session:
        return {name for name in session.scalars(query) if name}


@contextmanager
def _keeping(family: FamilySession, data: bytes | None, sha256: str) -> Generator[str | None]:
    """Yield the name a statement's file is kept under, or None when there is no file.

    The same content is kept once. A file written here is removed again if the block fails,
    so the block has to save the statement.

    Raises:
        StatementError: If ``data`` is not the file that was read.
    """
    import hashlib

    from penzo.importers import StatementError

    from ._files import _remove, _write

    if data is None:
        yield None
        return
    if hashlib.sha256(data).hexdigest() != sha256:
        raise StatementError("The file is not the one that was reviewed. Read it again.")
    folder = _folder(family)
    with _LOCK:
        name = next((n for n in _in_use(family, sha256) if (folder / n).is_file()), None)
        written = name is None
        if name is None:
            name = _write(folder, family._data_key, data)
        try:
            yield name
        except BaseException:
            if written:
                _remove(folder, name)
            raise


def _discard_unused(family: FamilySession) -> None:
    """Delete for good the files that no statement uses any more."""
    from ._files import _remove

    folder = _folder(family)
    with _LOCK:
        if not folder.is_dir():
            return
        used = _in_use(family)
        for path in folder.iterdir():
            if path.name not in used:
                _remove(folder, path.name)
