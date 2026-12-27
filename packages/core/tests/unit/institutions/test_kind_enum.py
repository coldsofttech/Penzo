from __future__ import annotations

import pickle
import runpy
from pathlib import Path

from penzo.institutions import Institution, InstitutionKind


def test_members_and_names() -> None:
    assert [(kind.name, kind.value, kind.full_name) for kind in InstitutionKind] == [
        ("BANK", "bank", "Bank"),
        ("BUILDING_SOCIETY", "building_society", "Building society"),
        ("COMPANY", "company", "Company"),
    ]
    assert Institution.NATIONWIDE.kind is InstitutionKind.BUILDING_SOCIETY


def test_a_member_can_be_pickled() -> None:
    assert pickle.loads(pickle.dumps(InstitutionKind.BANK)) is InstitutionKind.BANK  # noqa: S301


def test_the_type_stub_matches_the_institution_data() -> None:
    script = Path(__file__).parents[3] / "scripts" / "generate_stubs.py"
    generator = runpy.run_path(str(script))
    stub = generator["_stub"]("InstitutionKind")
    assert stub.read_text(encoding="utf-8") == generator["_render"]("InstitutionKind")
