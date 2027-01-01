from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo.money import Currency, Money, currency_codes


def test_members_match_the_currency_data() -> None:
    assert [member.value for member in Currency] == currency_codes()
    assert all(member.name == member.value for member in Currency)


def test_a_member_works_wherever_a_code_does() -> None:
    assert Money.from_string("12.50", Currency.GBP) == Money(1250, "GBP")
    assert Money(5, Currency.JPY).to_string() == "5"
    assert f"{Currency.GBP}" == "GBP"


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(Currency.GBP)) is Currency.GBP  # noqa: S301


def test_the_type_stub_matches_the_currency_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("Currency")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("Currency")
