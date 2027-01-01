from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo._config import _INSTITUTIONS_FILE, _load_table
from penzo.countries import Country
from penzo.institutions import Institution


def test_every_row_is_its_own_member() -> None:
    rows = _load_table(_INSTITUTIONS_FILE, "institutions")
    # A repeated name would silently become an alias of the first member.
    assert [p.name for p in Institution] == list(rows)
    assert all(p.value == p.full_name for p in Institution)


def test_countries() -> None:
    assert Institution.CAPITAL_ONE.countries == (Country.GB, Country.US)
    assert Institution.MONZO.countries == (Country.GB,)
    assert all(p.countries is not None for p in Institution)


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(Institution.MONZO)) is Institution.MONZO  # noqa: S301


def test_the_type_stub_matches_the_institution_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("Institution")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("Institution")
