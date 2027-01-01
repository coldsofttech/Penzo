"""What a client is told about a logged in family."""

from penzo.families import Family, FamilySession

from penzo_api.schemas.v1._families._models import (
    _Family,
)
from penzo_api.schemas.v1._session._models import (
    _Session,
)


def _describe(session: FamilySession, family: Family | None = None) -> _Session:
    """Describe a session, with a newer family record when one is given."""
    return _Session(
        family=_Family.model_validate(family or session.family),
        read_only=session.read_only,
        tax_region=session.tax_region,
        main_currency=session.main_currency,
        family_transfers=session.family_transfers,
        month_start_day=session.month_start_day,
        week_start_day=session.week_start_day,
        profile_id=session.profile_id,
        is_admin=session.is_admin,
        must_change_password=session.must_change_password,
    )
