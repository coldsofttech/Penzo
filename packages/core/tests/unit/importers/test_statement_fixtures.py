"""Every sample statement is compared, row by row, with its golden file.

A row needs no correction when its date, description, amount and balance all match. The share of
such rows for each bank and account type must not fall below ``accuracy.json``.

``PENZO_DRAFT_GOLDEN=1`` drafts the golden files that are missing, from what is read today. Check
every drafted row against its sample before committing it. An existing file is never replaced.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from penzo.importers._pdf._read import _read_pdf
from penzo.importers._profiles._match import _profile_mapping

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.accounts import Account
    from penzo.families import FamilySession

_Row = tuple[str | None, str, int, int | None]

_ROOT = Path(__file__).parents[2] / "fixtures" / "importers"
_BASELINE: dict[str, float] = json.loads((_ROOT / "accuracy.json").read_text(encoding="utf-8"))
_CURRENCIES = {"gb": "GBP", "in": "INR", "us": "USD"}
_SUFFIX = ".golden.json"
_FILES = sorted(
    path.relative_to(_ROOT).as_posix()
    for pattern in ("*.csv", "*.pdf")
    for path in _ROOT.rglob(pattern)
)


def _profile_of(name: str) -> str:
    """Return ``country/bank/account type`` for a sample."""
    country, bank, file = name.split("/")
    return f"{country}/{bank}/{Path(file).stem.split('_')[0]}"


_PROFILES = sorted({_profile_of(name) for name in _FILES})


def _golden(name: str) -> dict[str, Any]:
    content: dict[str, Any] = json.loads((_ROOT / f"{name}{_SUFFIX}").read_text(encoding="utf-8"))
    return content


def _account(session: FamilySession, profile: str) -> Account:
    country, bank, kind = profile.split("/")
    return session.accounts.create(
        "Main", kind, _CURRENCIES[country], institution=bank.title(), country=country.upper()
    )


def _read(session: FamilySession, account: Account, name: str, section: str | None) -> list[_Row]:
    """Return the rows that would be imported, in the order they are read."""
    staged = session.importers.read(
        account.id, (_ROOT / name).read_bytes(), file_name=Path(name).name, section=section
    )
    return [
        (
            row.date.isoformat() if row.date else None,
            row.description,
            row.amount_minor,
            row.balance_minor,
        )
        for row in staged.rows
        if row.include and row.amount_minor
    ]


def _score(expected: list[_Row], actual: list[_Row]) -> tuple[int, int]:
    """Return how many rows need no correction, out of how many. Missing and extra rows count."""
    from difflib import SequenceMatcher

    matcher = SequenceMatcher(a=expected, b=actual, autojunk=False)
    matched = sum(block.size for block in matcher.get_matching_blocks())
    return matched, max(len(expected), len(actual))


def test_every_statement_has_a_golden_file() -> None:
    golden = sorted(
        path.relative_to(_ROOT).as_posix().removesuffix(_SUFFIX)
        for path in _ROOT.rglob(f"*{_SUFFIX}")
    )

    assert golden == _FILES


def test_every_profile_has_a_baseline() -> None:
    assert sorted(_BASELINE) == _PROFILES


@pytest.mark.parametrize("profile", _PROFILES)
def test_accuracy_has_not_dropped(
    session: FamilySession, record_property: Callable[[str, object], None], profile: str
) -> None:
    account = _account(session, profile)
    matched = total = 0
    differing = []
    for name in (name for name in _FILES if _profile_of(name) == profile):
        golden = _golden(name)
        expected = [tuple(row) for row in golden["rows"]]
        right, rows = _score(expected, _read(session, account, name, golden.get("section")))
        matched, total = matched + right, total + rows
        if right != rows:
            differing.append(f"{name}: {right} of {rows} rows")

    accuracy = round(100 * matched / max(total, 1), 2)
    record_property("accuracy", (profile, matched, total))

    assert accuracy >= _BASELINE[profile], f"{accuracy}% is below the baseline: {differing}"


@pytest.mark.parametrize("name", [name for name in _FILES if name.endswith(".pdf")])
def test_statement_has_a_profile(name: str) -> None:
    country, bank, kind = _profile_of(name).split("/")
    data = (_ROOT / name).read_bytes()
    section = _golden(name).get("section")

    mapping = _profile_mapping(
        _read_pdf(data, section=section).columns,
        country=country.upper(),
        account_type=kind,
        bank=bank,
        file_type="pdf",
    )

    assert mapping is not None


@pytest.mark.skipif(not os.environ.get("PENZO_DRAFT_GOLDEN"), reason="only drafts golden files")
@pytest.mark.parametrize("name", _FILES)
def test_draft_golden_file(session: FamilySession, name: str) -> None:
    path = _ROOT / f"{name}{_SUFFIX}"
    if path.exists():
        return
    # For a file with several accounts, add a "section" to its golden file by hand first.
    rows = _read(session, _account(session, _profile_of(name)), name, None)
    lines = ",\n".join(f"    {json.dumps(row, ensure_ascii=False)}" for row in rows)
    path.write_text(f'{{\n  "rows": [\n{lines}\n  ]\n}}\n', encoding="utf-8", newline="\n")
