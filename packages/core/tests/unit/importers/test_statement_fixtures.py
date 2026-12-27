"""Every sample statement reads, with the figures worked out from the file itself."""

from __future__ import annotations

import itertools
import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from penzo.family import FamilySession

_ROOT = Path(__file__).parents[2] / "fixtures" / "importers"
_EXPECTED: dict[str, dict[str, Any]] = json.loads(
    (_ROOT / "expected.json").read_text(encoding="utf-8")
)
_CURRENCIES = {"gb": "GBP", "in": "INR", "us": "USD"}
_FILES = sorted(path.relative_to(_ROOT).as_posix() for path in _ROOT.rglob("*.csv"))


def _case(name: str) -> object:
    reason = _EXPECTED.get(name, {}).get("xfail")
    marks = [pytest.mark.xfail(reason=reason, strict=True)] if reason else []
    return pytest.param(name, id=name, marks=marks)


def test_every_statement_has_expected_figures() -> None:
    assert sorted(_EXPECTED) == _FILES


@pytest.mark.parametrize("name", [_case(name) for name in _FILES])
def test_statement_reads(session: FamilySession, name: str) -> None:
    country, bank, file = name.split("/")
    account = session.accounts.create(
        "Main",
        Path(file).stem.split("_")[0],
        _CURRENCIES[country],
        institution=bank.title(),
        country=country.upper(),
    )

    staged = session.importers.read(account.id, (_ROOT / name).read_bytes(), file_name=file)

    rows = [row for row in staged.rows if row.include and row.amount_minor]
    balances = [row for row in staged.rows if row.balance_minor is not None]
    dates = [row.date for row in rows if row.date]
    if balances and all(a >= b for a, b in itertools.pairwise(dates)):
        balances.reverse()
    amounts = [row.amount_minor for row in rows if row.amount_minor]
    assert {
        "rows": len(rows),
        "money_in": sum(amount for amount in amounts if amount > 0),
        "money_out": -sum(amount for amount in amounts if amount < 0),
        "closing_balance": balances[-1].balance_minor if balances else None,
    } == {key: value for key, value in _EXPECTED[name].items() if key != "xfail"}
