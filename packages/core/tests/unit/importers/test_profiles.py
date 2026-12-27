"""Bank profiles are checked against the schema and matched to the account's bank."""

from __future__ import annotations

from typing import Any

import pytest

from penzo.importers._csv import _read
from penzo.importers._profiles._headerless import _headerless_columns
from penzo.importers._profiles._load import _profile, _profiles
from penzo.importers._profiles._match import _profile_mapping

_HEADER = ["Date", "Description", "Amount", "Flag"]
_ENTRY: dict[str, Any] = {
    "account_types": ["credit"],
    "header": _HEADER,
    "date_format": "%d/%m/%Y",
    "columns": {"date": "Date", "description": "Description", "amount": "Amount"},
}


def test_every_bundled_profile_loads() -> None:
    assert {profile.country for profile in _profiles()} == {"GB", "IN", "US"}


@pytest.mark.parametrize(
    "change",
    [
        {"parser": "os:system"},
        {"columns": {"date": "Date", "description": "Missing", "amount": "Amount"}},
        {"columns": {"date": "Date", "description": "Description"}},
        {"columns": {**_ENTRY["columns"], "flag": "Flag"}},
        {"header": []},
    ],
)
def test_a_profile_outside_the_schema_is_refused(change: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="profile"):
        _profile("GB", frozenset({"bank"}), {**_ENTRY, **change})


def test_the_banks_own_profile_gives_the_formats() -> None:
    header = ["date", "description", "amount"]

    mapping = _profile_mapping(header, country="GB", account_type="credit", bank="American Express")

    assert mapping is not None
    assert (mapping.amount, mapping.date_format) == ("amount", "%d/%m/%Y")


def test_an_unknown_bank_has_its_formats_worked_out() -> None:
    header = ["Date", "Description", "Amount"]

    mapping = _profile_mapping(header, country="GB", account_type="credit", bank=None)

    assert mapping is not None
    assert (mapping.date_format, mapping.decimal) == (None, None)


def test_headings_no_profile_has_are_left_to_detection() -> None:
    header = ["When", "What", "How much"]

    assert _profile_mapping(header, country="GB", account_type="credit", bank="HSBC") is None


_WELLS = [["09/01/2025", "-4.50", "*", "", "SAMPLE COFFEE"]]


def test_a_file_with_no_headings_is_named_by_its_profile() -> None:
    table = _read(b'"09/01/2025","-4.50","*","","SAMPLE COFFEE"\n')

    assert table.columns == ["Date", "Amount", "Marker", "Check number", "Description"]
    assert table.rows == [(1, _WELLS[0])]


@pytest.mark.parametrize(
    "cells",
    [
        ["Date", "Amount", "Marker", "Check number", "Description"],
        ["09/01/2025", "-4.50", "x", "", "SAMPLE COFFEE"],
        ["09/01/2025", "four", "*", "", "SAMPLE COFFEE"],
        ["09/01/2025", "-4.50", "*", "SAMPLE COFFEE"],
    ],
)
def test_other_files_are_not_taken_for_one_with_no_headings(cells: list[str]) -> None:
    assert _headerless_columns([*_WELLS, cells]) is None


def test_a_profile_with_no_headings_needs_something_to_be_found_by() -> None:
    with pytest.raises(ValueError, match="profile"):
        _profile("US", frozenset({"bank"}), {**_ENTRY, "headerless": True})


@pytest.mark.parametrize("account_type", ["current", "savings"])
def test_monzo_pdf_statements_have_a_profile(account_type: str) -> None:
    header = ["Date", "Description", "(GBP) Amount", "(GBP) Balance"]

    mapping = _profile_mapping(
        header, country="GB", account_type=account_type, bank="Monzo", file_type="pdf"
    )

    assert mapping is not None
    assert (mapping.amount, mapping.balance) == ("(GBP) Amount", "(GBP) Balance")
    assert mapping.date_format == "%d/%m/%Y"
