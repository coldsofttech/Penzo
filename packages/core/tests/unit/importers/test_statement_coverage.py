"""Every bank named in a bundled profile has two sample statements for each account type."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from penzo.importers._profiles._load import _bank_key, _data_dir

_ROOT = Path(__file__).parents[2] / "fixtures" / "importers"
# Other names of a bank that already has samples under its main name.
_ALIASES = {
    "Axis Bank",
    "BofA",
    "Citibank",
    "HDFC Bank",
    "ICICI Bank",
    "Kotak Mahindra Bank",
    "SBI Card",
    "State Bank of India",
}
# Brands that share a profile file but do not offer every account type in it.
_ONLY_TYPES = {"MBNA": {"credit"}}
_MINIMUM = 2


def _cases() -> list[tuple[str, str, str]]:
    """Return every ``(country, bank, account type)`` the profiles support."""
    cases = []
    for path in sorted(_data_dir().glob("*/*.toml")):
        content = tomllib.loads(path.read_text(encoding="utf-8"))
        types = {kind for entry in content["profile"] for kind in entry["account_types"]}
        cases += [
            (path.parent.name, bank, kind)
            for bank in content["banks"]
            if bank not in _ALIASES
            for kind in sorted(_ONLY_TYPES.get(bank, types))
        ]
    return cases


@pytest.mark.parametrize(("country", "bank", "kind"), _cases())
def test_bank_has_two_statements(country: str, bank: str, kind: str) -> None:
    samples = [
        path
        for path in (_ROOT / country / _bank_key(bank)).glob(f"{kind}*")
        if path.suffix in (".csv", ".pdf") and path.stem.split("_")[0] == kind
    ]

    assert len(samples) >= _MINIMUM, f"{bank} {kind} needs {_MINIMUM} sample statements"
