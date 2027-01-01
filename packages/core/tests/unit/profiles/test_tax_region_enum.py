from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo.countries import Country
from penzo.profiles import TaxRegion


def test_members_and_saved_values() -> None:
    assert [(member.name, member.value) for member in TaxRegion] == [
        ("UK", "UK"),
        ("INDIA", "IN"),
        ("US", "US"),
    ]


def test_text_forms_and_country() -> None:
    assert (TaxRegion.UK.code, TaxRegion.UK.full_name) == ("UK", "United Kingdom")
    assert [member.country for member in TaxRegion] == [Country.GB, Country.IN, Country.US]


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(TaxRegion.INDIA)) is TaxRegion.INDIA  # noqa: S301


def test_the_type_stub_matches_the_tax_region_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("TaxRegion")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("TaxRegion")
