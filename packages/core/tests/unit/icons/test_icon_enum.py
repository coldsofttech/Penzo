from __future__ import annotations

import runpy
from pathlib import Path
from typing import TYPE_CHECKING

from penzo.icons import Icon, list_icons

if TYPE_CHECKING:
    from penzo.families import FamilySession


def test_there_is_a_member_for_each_free_icon() -> None:
    assert [member.value for member in Icon] == [icon.name for icon in list_icons()]
    assert (Icon.PIGGY_BANK, Icon.PIGGY_BANK.full_name) == ("piggy-bank", "Piggy bank")


def test_a_member_chooses_the_icon(session: FamilySession) -> None:
    made = session.categories.create("Markets", icon=Icon.BASKET)
    assert next(c for c in session.categories.list() if c.id == made.id).icon == "basket"


def test_the_type_stub_matches_the_icon_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("Icon")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("Icon")
