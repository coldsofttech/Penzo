"""Statement import: read a file, review the rows, then save them."""

from collections.abc import Callable

from fastapi import APIRouter
from penzo.families import FamilySession
from penzo.importers import (
    ColumnMapping,
    ImportRow,
    StagedImport,
)

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._importers._read import (
    _read_staged,
)
from penzo_api.schemas.v1._importers._models import (
    _BalanceCheck,
    _BalanceRows,
    _Commit,
    _File,
    _Format,
    _FormatName,
    _Formats,
    _FormatSave,
    _Options,
    _Password,
    _Read,
    _Row,
    _Staged,
    _Suggestion,
    _Summary,
)

router = APIRouter(route_class=_CoreRoute, tags=["importers"])


def _bytes(content: str) -> bytes:
    import base64
    import binascii

    from penzo.importers import StatementError

    try:
        return base64.b64decode(content, validate=True)
    except (binascii.Error, ValueError):
        raise StatementError("The file was not sent correctly.") from None


@router.get("/importers/options", summary="What the plan lets an import do")
def get_options(signed_in: _SignedInDep) -> _Options:
    return _Options(several_files=signed_in.session.importers.can_import_several())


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


def _import_rows(rows: list[_Row]) -> tuple[ImportRow, ...]:
    return tuple(ImportRow(**row.model_dump()) for row in rows)


@router.post("/importers/balance-check", summary="Check the running balance of reviewed rows")
def check_balances(body: _BalanceRows, signed_in: _SignedInDep) -> _BalanceCheck:
    """Nothing is saved. The status is ``locked`` when the plan does not include the warning."""
    check = signed_in.session.importers.check_balances(_import_rows(body.rows), invert=body.invert)
    return _BalanceCheck.model_validate(check)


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
    # Saving reads only the account, currency, file, rows and invert.
    content = None if body.content is None else _bytes(body.content)
    staged = StagedImport(
        account_id=body.account_id,
        file_name=body.file_name,
        file_sha256=body.file_sha256,
        currency=body.currency or "",
        columns=(),
        mapping=ColumnMapping(date="", description="", invert=body.invert),
        rows=_import_rows(body.rows),
        content=content,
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
