"""What each kind of export is called, and how its bytes are made."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo import Client
    from penzo.families import FamilySession

__all__: list[str] = []


def _prepare(
    kind: str, options: dict[str, Any], client: Client, session: FamilySession
) -> tuple[str, Callable[[], bytes]]:
    """Return the file name to suggest and the function that builds the file.

    What is wrong with the request is refused here, before anyone is asked where to save.
    """
    import datetime as dt

    from penzo_api.schemas.v1._exports._models import _FamilyExport, _TransactionExport

    today = dt.date.today()
    if kind == "family":
        session.require_admin()
        chosen = _FamilyExport.model_validate(options).file_format

        def family() -> bytes:
            from penzo.exports import full_export

            return full_export(session, chosen).content

        return f"penzo-export-{today}.zip", family

    if kind == "profile":
        mine = _FamilyExport.model_validate(options).file_format

        def profile() -> bytes:
            from penzo.exports import profile_export

            return profile_export(session, mine).content

        return f"penzo-my-data-{today}.zip", profile

    if kind == "regular.csv" or kind.startswith("exports.regular-"):

        def regular() -> bytes:
            import base64

            if kind == "regular.csv":
                from penzo.exports import regular_payments_csv

                return regular_payments_csv(session, options)
            return base64.b64decode(client.run_addon_action(kind, session, options)["data"])

        extension = {"regular.csv": "csv", "exports.regular-excel": "xlsx"}.get(kind, "pdf")
        return f"penzo-regular-payments-{today}.{extension}", regular

    wanted = _TransactionExport.model_validate(options).model_dump()
    name = f"penzo-transactions-{today}"
    if kind == "csv":

        def csv() -> bytes:
            from penzo.exports import to_csv, transaction_table

            table = transaction_table(session, wanted)
            return to_csv(table.headers, table.rows)

        return f"{name}.csv", csv

    def addon() -> bytes:
        import base64

        return base64.b64decode(client.run_addon_action(kind, session, wanted)["data"])

    return f"{name}.{'xlsx' if kind == 'exports.excel' else 'pdf'}", addon
