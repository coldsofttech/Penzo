"""The files a family can take away: the transaction view, and everything at once."""

from typing import Literal

from fastapi import APIRouter

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._exports._models import _ExportFile, _TransactionExport

router = APIRouter(route_class=_CoreRoute, tags=["exports"])


@router.post("/exports/transactions", summary="Export the transaction view as CSV")
def export_transactions(body: _TransactionExport, signed_in: _SignedInDep) -> _ExportFile:
    """Return every transaction that matches, with the chosen columns."""
    import datetime as dt

    from penzo.exports import ExportFile, to_csv, transaction_table

    table = transaction_table(signed_in.session, body.model_dump())
    name = f"penzo-transactions-{dt.date.today()}.csv"
    made = ExportFile(name, "text/csv", to_csv(table.headers, table.rows))
    return _ExportFile.model_validate(made.as_dict())


@router.post("/exports/family", summary="Export everything the family entered (admin)")
def export_family(
    signed_in: _SignedInDep, file_format: Literal["csv", "json"] = "csv"
) -> _ExportFile:
    """Return an unencrypted zip with a file of the chosen format for each kind of record."""
    from penzo.exports import full_export

    return _ExportFile.model_validate(full_export(signed_in.session, file_format).as_dict())


@router.post("/exports/profile", summary="Export what the signed-in profile entered")
def export_profile(
    signed_in: _SignedInDep, file_format: Literal["csv", "json"] = "csv"
) -> _ExportFile:
    """Return the same zip as the family export, holding the signed-in profile alone."""
    from penzo.exports import profile_export

    return _ExportFile.model_validate(profile_export(signed_in.session, file_format).as_dict())
