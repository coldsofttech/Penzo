from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo.profiles import Avatar


def test_members_are_named_after_their_values() -> None:
    assert all(member.name == member.value.upper() and member.full_name for member in Avatar)
    assert [member.value for member in Avatar][:3] == ["bug", "bird", "piggy_bank"]


def test_short_and_full_forms() -> None:
    assert (Avatar.PIGGY_BANK.code, Avatar.PIGGY_BANK.full_name) == ("piggy_bank", "Piggy bank")
    assert Avatar("star") is Avatar.STAR


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(Avatar.STAR)) is Avatar.STAR  # noqa: S301


def test_the_type_stub_matches_the_avatar_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("Avatar")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("Avatar")
