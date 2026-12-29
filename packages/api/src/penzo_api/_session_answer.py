"""What a client is told about a logged in family."""

from penzo.family import Family, FamilySession

from penzo_api._schemas import _Family, _Session


def _describe(session: FamilySession, family: Family | None = None) -> _Session:
    """Describe a session, with a newer family record when one is given."""
    return _Session(
        family=_Family.model_validate(family or session.family),
        read_only=session.read_only,
        tax_region=session.tax_region,
        main_currency=session.main_currency,
        family_transfers=session.family_transfers,
        profile_id=session.profile_id,
        is_admin=session.is_admin,
        must_change_password=session.must_change_password,
    )
