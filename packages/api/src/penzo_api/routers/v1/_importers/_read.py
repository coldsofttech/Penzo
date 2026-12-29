"""Reading a statement into the response the review screen takes."""

from collections.abc import Callable

from penzo.families import FamilySession
from penzo.importers import (
    ColumnMapping,
    MappingRequiredError,
    PasswordRequiredError,
    SectionRequiredError,
    YearRequiredError,
)

from penzo_api.schemas.v1._importers._models import (
    _Read,
    _Staged,
)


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
            currency=body.currency,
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
            "digit_groups": currency.digit_groups,
            "file_name": staged.file_name,
            "file_sha256": staged.file_sha256,
            "file_type": staged.file_type,
            "layout": staged.layout,
            "format_id": staged.format_id,
        },
        from_attributes=True,
    )
