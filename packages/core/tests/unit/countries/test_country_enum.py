from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo.countries import Country, country_codes


def test_members_match_the_country_data() -> None:
    assert [member.value for member in Country] == country_codes()
    assert all(member.name == member.value and member.full_name for member in Country)


def test_short_and_full_forms() -> None:
    assert (Country.IN.code, Country.IN.full_name) == ("IN", "India")
    assert Country("GB").full_name == "United Kingdom"
    assert Country.IN == "IN"


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(Country.IN)) is Country.IN  # noqa: S301


def test_the_type_stub_matches_the_country_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("Country")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("Country")
