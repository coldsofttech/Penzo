"""Reading a CSV or PDF statement into rows for review."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from penzo.accounts import Account
    from penzo.family._session import FamilySession

    from ._model import ColumnMapping, StagedImport
    from ._shared import _Table

__all__: list[str] = []


def _source(source: bytes | str | Path, file_name: str | None) -> tuple[bytes, str]:
    """Return the file's contents and the name to record."""
    from pathlib import Path

    from ._errors import StatementError
    from ._pdf._open import _settings as _pdf_settings
    from ._shared import _settings

    if isinstance(source, bytes):
        data = source
    else:
        path = Path(source)
        file_name = file_name or path.name
        limit = max(_settings()["max_bytes"], _pdf_settings()["max_bytes"])
        try:
            with path.open("rb") as file:
                data = file.read(limit + 1)
        except OSError:
            raise StatementError("The file could not be opened.") from None
    # Keep only the name: a folder in it says nothing and may be private.
    file_name = (file_name or "").replace("\\", "/").rsplit("/", 1)[-1].strip()[:255]
    if not file_name:
        raise StatementError("A file name is required.")
    return data, file_name


def _pdf_table(
    family: FamilySession,
    account: Account,
    data: bytes,
    password: str | None,
    remember: bool,
    section: str | None,
    year: int | None,
    progress: Callable[[int, int], None] | None,
    cancelled: Callable[[], bool] | None,
) -> _Table:
    """Open with the password given, or else the one remembered for the account."""
    from penzo.countries import Country

    from ._errors import PasswordRequiredError
    from ._passwords import _remember, _remembered
    from ._pdf._read import _read_pdf

    used = password or _remembered(family, account.id)
    try:
        table = _read_pdf(
            data,
            used,
            section=section,
            month_first=account.country == Country.US,
            year=year,
            progress=progress,
            cancelled=cancelled,
        )
    except PasswordRequiredError:
        if password:
            raise
        # A remembered password that no longer works is not the person's mistake.
        raise PasswordRequiredError("This PDF needs a password.") from None
    if remember and password:
        _remember(family, account.id, password)
    return table


def _stage(
    family: FamilySession,
    account: Account,
    source: bytes | str | Path,
    *,
    file_name: str | None,
    mapping: ColumnMapping | None,
    password: str | None,
    remember_password: bool,
    section: str | None,
    year: int | None,
    progress: Callable[[int, int], None] | None,
    cancelled: Callable[[], bool] | None,
) -> StagedImport:
    import hashlib
    from dataclasses import replace

    from penzo.countries import Country

    from .._config import _IMPORTERS_FILE, _load_table
    from ._csv import _read
    from ._detect import _detect
    from ._duplicates import _mark
    from ._errors import MappingRequiredError
    from ._model import StagedImport
    from ._normalise import _check_mapping, _complete, _inverted, _rows
    from ._pdf._open import _is_pdf
    from ._profiles._match import _profile_mapping

    data, file_name = _source(source, file_name)
    file_type = "pdf" if _is_pdf(data) else "csv"
    if file_type == "pdf":
        table = _pdf_table(
            family, account, data, password, remember_password, section, year, progress, cancelled
        )
    else:
        table = _read(data)
    sample_rows = _load_table(_IMPORTERS_FILE, "rows")["sample_rows"]
    chosen = mapping or _profile_mapping(
        table.columns,
        country=str(account.country),
        account_type=account.type.value,
        bank=account.institution,
        file_type=file_type,
    )
    if chosen is None:
        chosen = _detect(table.columns)
        # A PDF often prints a day's date once, above all its rows.
        if chosen is not None and file_type == "pdf":
            chosen = replace(chosen, fill_dates=True)
    if chosen is None:
        raise MappingRequiredError(
            "Choose which columns hold the date, description and amount.",
            table.columns,
            [cells for _, cells in table.rows[:sample_rows]],
        )
    _check_mapping(chosen, table.columns)
    month_first = account.country == Country.US
    complete = _complete(chosen, table, month_first=month_first)
    is_card = account.type.value == "credit"
    if mapping is None and is_card and complete.amount and not complete.flag:
        complete = replace(complete, invert=_inverted(complete, table, account.currency))
    rows = _rows(table, complete, account.currency)
    with family._sessions()() as session:
        rows = _mark(session, account.id, rows)
    return StagedImport(
        account_id=account.id,
        file_name=file_name,
        file_sha256=hashlib.sha256(data).hexdigest(),
        currency=account.currency,
        columns=tuple(table.columns),
        mapping=complete,
        rows=tuple(rows),
        sample=tuple(tuple(cells) for _, cells in table.rows[:sample_rows]),
        file_type=file_type,
    )
