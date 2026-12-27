from __future__ import annotations

import pytest

from penzo.accounts._rules import _clean_institution
from penzo.institutions import Institution, InstitutionKind


@pytest.mark.parametrize("institution", list(Institution))
def test_every_institution_has_a_kind_and_is_stored_as_its_name(institution: Institution) -> None:
    assert isinstance(institution.kind, InstitutionKind)
    assert _clean_institution(institution) == institution.value


def test_a_member_is_its_name_and_carries_its_kind() -> None:
    assert Institution("HSBC") is Institution.HSBC
    assert Institution.PAYPAL == "PayPal"  # type: ignore[comparison-overlap]
    assert Institution.HSBC.kind is InstitutionKind.BANK
    assert Institution.NATIONWIDE.kind is InstitutionKind.BUILDING_SOCIETY
    assert Institution.PAYPAL.kind is InstitutionKind.COMPANY


def test_other_institutions_can_still_be_typed() -> None:
    assert _clean_institution("My Credit Union") == "My Credit Union"
