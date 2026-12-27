"""Statement import: read a file, review the rows, then save them."""

from collections.abc import Callable

from fastapi import APIRouter
from penzo.family import FamilySession
from penzo.importers import (
    ColumnMapping,
    ImportRow,
    MappingRequiredError,
    PasswordRequiredError,
    SectionRequiredError,
    StagedImport,
    YearRequiredError,
)

from penzo_api._deps import _SignedInDep
from penzo_api._importer_schemas import (
    _Commit,
    _File,
    _Format,
    _FormatName,
    _Formats,
    _FormatSave,
    _Password,
    _Read,
    _Staged,
    _Suggestion,
    _Summary,
)
from penzo_api._routing import _CoreRoute

router = APIRouter(route_class=_CoreRoute, tags=["importers"])


def _bytes(content: str) -> bytes:
    import base64
    import binascii

    from penzo.importers import StatementError

    try:
        return base64.b64decode(content, validate=True)
    except (binascii.Error, ValueError):
        raise StatementError("The file was not sent correctly.") from None


@router.post("/importers/suggest", summary="Suggest the account for a statement")
def suggest_account(body: _File, signed_in: _SignedInDep) -> _Suggestion:
    """The account whose number appears in the file, when only one does."""
    found = signed_in.session.importers.suggest_account(_bytes(body.content))
    return _Suggestion(account_id=found)


@router.post("/importers/read", summary="Read a statement for review")
def read_statement(body: _Read, signed_in: _SignedInDep) -> _Staged:
    """Nothing is saved. A null ``mapping`` means the columns have to be chosen, unless
    ``password_problem`` says the PDF has to be unlocked first or ``sections`` lists the
    accounts it covers, one of which has to be sent back as ``section``. ``year_problem`` says the
    PDF's dates have no year, so ``year`` has to be sent.
    """
    return _read_staged(signed_in.session, body, _bytes(body.content))


def _read_staged(
    session: FamilySession,
    body: _Read,
    data: bytes,
    progress: Callable[[int, int], None] | None = None,
    cancelled: Callable[[], bool] | None = None,
) -> _Staged:
    from penzo.money import Currency, Money

    mapping = ColumnMapping(**body.mapping.model_dump()) if body.mapping else None
    try:
        staged = session.importers.read(
            body.account_id,
            data,
            file_name=body.file_name,
            mapping=mapping,
            password=body.password,
            remember_password=body.remember_password,
            section=body.section,
            year=body.year,
            progress=progress,
            cancelled=cancelled,
        )
    except MappingRequiredError as exc:
        file_type = "pdf" if data.startswith(b"%PDF-") else "csv"
        return _Staged(columns=exc.columns, sample=exc.sample, file_type=file_type)
    except PasswordRequiredError as exc:
        return _Staged(columns=[], password_problem=str(exc), file_type="pdf")
    except SectionRequiredError as exc:
        return _Staged(columns=[], sections=exc.sections, file_type="pdf")
    except YearRequiredError as exc:
        return _Staged(columns=[], year_problem=str(exc), file_type="pdf")
    currency = Currency(staged.currency)
    return _Staged.model_validate(
        {
            "mapping": staged.mapping,
            "columns": list(staged.columns),
            "rows": list(staged.rows),
            "sample": [list(cells) for cells in staged.sample],
            "currency": staged.currency,
            "exponent": Money(0, staged.currency).exponent,
            "symbol": currency.symbol,
            "decimal_separator": currency.decimal_separator,
            "thousands_separator": currency.thousands_separator,
            "file_name": staged.file_name,
            "file_sha256": staged.file_sha256,
            "file_type": staged.file_type,
            "layout": staged.layout,
            "format_id": staged.format_id,
        },
        from_attributes=True,
    )


@router.post("/importers/commit", summary="Save reviewed rows")
def commit_statement(body: _Commit, signed_in: _SignedInDep) -> _Summary:
    """Save every row marked ``include``, or none of them."""
    return _save_rows(signed_in.session, body)


def _save_rows(
    session: FamilySession,
    body: _Commit,
    progress: Callable[[int, int], None] | None = None,
    cancelled: Callable[[], bool] | None = None,
) -> _Summary:
    # Saving reads only the account, file, rows and invert; the currency comes from the account.
    staged = StagedImport(
        account_id=body.account_id,
        file_name=body.file_name,
        file_sha256=body.file_sha256,
        currency="",
        columns=(),
        mapping=ColumnMapping(date="", description="", invert=body.invert),
        rows=tuple(ImportRow(**row.model_dump()) for row in body.rows),
    )
    summary = session.importers.commit(staged, progress=progress, cancelled=cancelled)
    return _Summary.model_validate(summary)


@router.get("/importers/formats", summary="List the statement formats for an account")
def list_formats(account_id: str, signed_in: _SignedInDep) -> _Formats:
    """The formats for the account's bank and type, and whether you can add one."""
    formats = signed_in.session.importers.formats
    return _Formats(
        can_save=formats.can_save(),
        formats=[_Format.model_validate(each) for each in formats.list(account_id)],
    )


@router.post("/importers/formats", summary="Save a statement format")
def save_format(body: _FormatSave, signed_in: _SignedInDep) -> _Format:
    """Replaces the format with the same name, bank and type. A junior cannot do this."""
    saved = signed_in.session.importers.formats.save(
        body.account_id,
        body.name,
        ColumnMapping(**body.mapping.model_dump()),
        body.columns,
        institution=body.institution,
        account_type=body.account_type,
        file_type=body.file_type,
    )
    return _Format.model_validate(saved)


@router.delete("/importers/formats/{format_id}", status_code=204, summary="Delete a format")
def delete_format(format_id: str, signed_in: _SignedInDep) -> None:
    """Only its creator or the admin can."""
    signed_in.session.importers.formats.delete(format_id)


@router.get("/importers/formats/all", summary="List every statement format")
def list_all_formats(signed_in: _SignedInDep) -> list[_Format]:
    """Only the admin can."""
    return [_Format.model_validate(each) for each in signed_in.session.importers.formats.all()]


@router.patch("/importers/formats/{format_id}", summary="Rename a statement format")
def rename_format(format_id: str, body: _FormatName, signed_in: _SignedInDep) -> _Format:
    """Only its creator or the admin can."""
    renamed = signed_in.session.importers.formats.rename(format_id, body.name)
    return _Format.model_validate(renamed)


@router.get("/importers/passwords/{account_id}", summary="Check for a saved PDF password")
def get_password(account_id: str, signed_in: _SignedInDep) -> _Password:
    """Says only whether there is one."""
    return _Password(saved=signed_in.session.importers.has_password(account_id))


@router.delete(
    "/importers/passwords/{account_id}", status_code=204, summary="Forget a saved PDF password"
)
def forget_password(account_id: str, signed_in: _SignedInDep) -> None:
    signed_in.session.importers.forget_password(account_id)
