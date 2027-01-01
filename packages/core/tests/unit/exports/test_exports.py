from __future__ import annotations

import csv
import io
import json
import zipfile
from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from penzo.exports import full_export, safe_cell, to_csv, transaction_table

if TYPE_CHECKING:
    from penzo.families import FamilySession


@pytest.fixture(autouse=True)
def _free(monkeypatch: pytest.MonkeyPatch) -> None:
    """Export as Free does, whatever add-ons are installed here."""
    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [])


def _spend(session: FamilySession) -> None:
    account = session.accounts.create("Purse", "cash", "GBP")
    session.transactions.add(account.id, date(2026, 1, 1), -849, description="=HYPERLINK(1)")
    session.transactions.add(account.id, date(2026, 1, 2), 1000, description="Gift")


def _exported(session: FamilySession) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return the records and the manifest of a JSON export."""
    with zipfile.ZipFile(io.BytesIO(full_export(session, "json").content)) as archive:
        read = {
            name.removesuffix(".json"): json.loads(archive.read(name))
            for name in archive.namelist()
        }
    manifest = read.pop("manifest")
    return read, manifest


def test_text_is_never_a_formula_in_csv() -> None:
    read = list(csv.reader(io.StringIO(to_csv(["A"], [["=1+1"], [-5]]).decode("utf-8-sig"))))

    assert read == [["A"], ["'=1+1"], ["-5"]]
    assert safe_cell("Tea") == "Tea"


def test_the_table_holds_the_chosen_columns_the_currency_and_totals(
    session: FamilySession,
) -> None:
    _spend(session)

    table = transaction_table(
        session, {"columns": ["amount", "date"], "filters": {"direction": "out"}}
    )

    assert table.keys == ("date", "merchant", "description", "currency", "amount")
    assert [(str(row[0]), str(row[-1])) for row in table.rows] == [("2026-01-01", "-8.49")]
    assert [(c, str(i), str(o)) for c, i, o in table.totals] == [("GBP", "0.00", "8.49")]


def test_the_full_export_holds_what_the_family_entered(session: FamilySession) -> None:
    _spend(session)

    data, manifest = _exported(session)

    assert manifest["counts"]["transactions"] == 2
    for empty in ("categories", "merchants", "rules"):
        assert manifest["counts"][empty] == 0
        assert empty not in data
    assert not {"category_rules", "statement_formats"} & set(data)


def test_a_category_and_its_subcategory_get_a_column_each(session: FamilySession) -> None:
    pets = session.categories.create("Critters")
    food = session.categories.create("Kibble", parent_id=pets.id)
    account = session.accounts.create("Purse", "cash", "GBP")
    session.transactions.add(account.id, date(2026, 1, 1), -100, category_id=food.id)

    table = transaction_table(session, {"columns": ["category"]})

    row = dict(zip(table.headers, table.rows[0], strict=True))
    assert (row["Category"], row["Sub-category"]) == ("Critters", "Kibble")


def test_the_full_export_names_things_and_holds_no_internal_ids(session: FamilySession) -> None:
    _spend(session)
    pets = session.categories.create("Critters")
    session.categories.create("Kibble", parent_id=pets.id)

    data, _ = _exported(session)

    keys = {key for records in data.values() for record in records for key in record}
    assert not {key for key in keys if key == "id" or key.endswith("_id")}
    assert not {"icon", "avatar"} & keys
    owner = data["profiles"][0]["name"]
    assert data["accounts"][0]["profile"] == owner
    assert {(row["profile"], row["is_fee"]) for row in data["transactions"]} == {(owner, False)}
    kibble = next(row for row in data["categories"] if row["name"] == "Kibble")
    assert kibble["parent_name"] == "Critters"
    assert kibble["owner"] in (owner, "Family")


@pytest.mark.parametrize("file_format", ["csv", "json"])
def test_the_full_export_holds_one_file_of_the_chosen_format_for_each_kind_with_entries(
    session: FamilySession, file_format: str
) -> None:
    with zipfile.ZipFile(io.BytesIO(full_export(session, file_format).content)) as archive:
        names = set(archive.namelist()) - {"manifest.json"}
        kinds = json.loads(archive.read("manifest.json"))["counts"]

    assert names == {f"{kind}.{file_format}" for kind, count in kinds.items() if count}


def test_the_full_export_refuses_another_format(session: FamilySession) -> None:
    with pytest.raises(ValueError, match="csv or json"):
        full_export(session, "xml")
