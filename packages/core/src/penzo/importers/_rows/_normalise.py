"""Turning a table and a mapping into rows for review."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .._model import ColumnMapping, ImportRow
    from .._shared import _Table

__all__: list[str] = []


def _check_mapping(mapping: ColumnMapping, columns: list[str]) -> None:
    from .._errors import StatementError

    money = (mapping.amount, mapping.debit, mapping.credit)
    chosen = [mapping.date, mapping.description, mapping.balance, mapping.transaction_id]
    chosen += [mapping.flag, *money]
    if any(name is not None and name not in columns for name in chosen):
        raise StatementError("The mapping names a column that is not in the file.")
    if (mapping.amount is None) == (mapping.debit is None and mapping.credit is None):
        raise StatementError("Choose either an amount column, or debit and credit columns.")
    if mapping.flag is not None and (mapping.amount is None or not mapping.credit_values):
        raise StatementError("A money in or out column needs an amount column and its values.")
    if mapping.decimal not in (None, ".", ","):
        raise StatementError("The decimal separator must be a full stop or a comma.")


def _complete(mapping: ColumnMapping, table: _Table, *, month_first: bool) -> ColumnMapping:
    """Fill in the date format and decimal separator."""
    from dataclasses import replace

    from .._errors import MappingRequiredError
    from ._values import _date_format, _decimal_mark

    def _values(name: str | None) -> list[str]:
        if name is None:
            return []
        index = table.columns.index(name)
        return [cells[index] for _, cells in table.rows if index < len(cells)]

    date_format = mapping.date_format or _date_format(_values(mapping.date), month_first)
    if date_format is None:
        raise MappingRequiredError(
            "The dates could not be read. Choose the date column and format.",
            table.columns,
            [cells for _, cells in table.rows[:5]],
        )
    money = [v for n in (mapping.amount, mapping.debit, mapping.credit) for v in _values(n)]
    decimal = mapping.decimal or _decimal_mark(money)
    return replace(mapping, date_format=date_format, decimal=decimal)


def _inverted(mapping: ColumnMapping, table: _Table, currency: str) -> bool:
    """Say whether most amounts are positive, as when a card file lists spending that way."""
    from ._values import _amount

    index = table.columns.index(mapping.amount or "")
    amounts = [
        _amount(cells[index], mapping.decimal or ".", currency)
        for _, cells in table.rows
        if index < len(cells)
    ]
    signed = [amount for amount in amounts if amount]
    return sum(amount > 0 for amount in signed) * 2 > len(signed)


def _rows(table: _Table, mapping: ColumnMapping, currency: str) -> list[ImportRow]:
    """Read every line that looks like a transaction. Unreadable ones are kept, not included."""
    from ..._config import _IMPORTERS_FILE, _load_table
    from .._model import ImportRow
    from ._values import _amount, _date, _says_direction

    at = {name: index for index, name in enumerate(table.columns)}
    decimal = mapping.decimal or "."
    not_transactions = _load_table(_IMPORTERS_FILE, "rows")["not_transactions"]
    money_in = {value.casefold() for value in mapping.credit_values}
    rows: list[ImportRow] = []
    previous = None
    for line, cells in table.rows:

        def _cell(name: str | None, cells: list[str] = cells) -> str:
            return "" if name is None or at[name] >= len(cells) else cells[at[name]]

        def _money(name: str | None) -> int | None:
            return _amount(_cell(name), decimal, currency)

        description = " ".join(_cell(mapping.description).split())[:500]
        written = _cell(mapping.date)
        date = _date(written, mapping.date_format or "") or _date(written, "%Y-%m-%d")
        if mapping.fill_dates and not written:
            date = previous
        previous = date
        if mapping.amount is not None:
            text = _cell(mapping.amount)
            amount = _money(mapping.amount)
            if amount is not None and mapping.flag is not None:
                incoming = _cell(mapping.flag).casefold() in money_in
                amount = abs(amount) if incoming else -abs(amount)
            if amount is not None and mapping.invert and not _says_direction(text):
                amount = -amount
        else:
            debit, credit = _money(mapping.debit), _money(mapping.credit)
            text = _cell(mapping.debit) + _cell(mapping.credit)
            amount = None
            if debit or credit:
                amount = abs(credit or 0) - abs(debit or 0)
            elif debit == 0 or credit == 0:
                amount = 0
        if not text and (
            date is None or any(w in description.casefold() for w in not_transactions)
        ):
            continue
        problem = None
        if date is None:
            problem = "The date could not be read."
        elif amount is None:
            problem = "The amount could not be read."
        rows.append(
            ImportRow(
                date=date,
                description=description,
                amount_minor=amount,
                balance_minor=_money(mapping.balance),
                line=line,
                problem=problem,
                include=problem is None,
                external_id=_cell(mapping.transaction_id).strip()[:100] or None,
            )
        )
    return rows
