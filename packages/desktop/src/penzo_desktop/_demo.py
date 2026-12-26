"""A throwaway data folder for ``--demo``, optionally filled with sample data."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import date
    from pathlib import Path

    from penzo import Client
    from penzo.family import FamilySession

_PREFIX = "penzo-demo-"
_DATA_DIR_VARIABLE = "PENZO_API_DATA_DIR"
_FAMILY = "Demo Family"
# Protects only the throwaway sample data, so it is safe to publish.
_PASSWORD = "penzo-demo-password"  # noqa: S105
_ADMIN = "Alex"
# Name, profile type, age in years and avatar.
_MEMBERS = (("Sam", "adult", 38, "bird"), ("Riley", "junior", 10, "bug"))


@contextmanager
def _demo_data(*, seed: bool = False) -> Iterator[Path]:
    """Keep all data in a new temporary folder, and delete it on the way out.

    Families, settings, licence and preferences all live in the data folder, so nothing of the
    user's own is read or changed. A file still open is left behind for Windows to clean up.

    Args:
        seed: Add the sample family and profiles before handing the folder over.
    """
    import os
    import shutil
    import tempfile
    from pathlib import Path

    from penzo_api import logout_all
    from penzo_api.config import get_settings

    folder = Path(tempfile.mkdtemp(prefix=_PREFIX))
    before = os.environ.get(_DATA_DIR_VARIABLE)
    os.environ[_DATA_DIR_VARIABLE] = str(folder)
    get_settings.cache_clear()
    try:
        if seed:
            _seed(folder)
        yield folder
    finally:
        logout_all()
        if before is None:
            os.environ.pop(_DATA_DIR_VARIABLE, None)
        else:
            os.environ[_DATA_DIR_VARIABLE] = before
        get_settings.cache_clear()
        shutil.rmtree(folder, ignore_errors=True)


def _seed(folder: Path) -> None:
    """Create the sample family and accounts in ``folder``. Profiles share one password."""
    import penzo

    with penzo.client(folder) as client:
        client.family.create(_FAMILY, _PASSWORD, _ADMIN, _born(40))
        _add_members(client)


def _add_members(client: Client) -> None:
    session = client.family.login(_FAMILY, _PASSWORD)
    _add_institutions(session)
    _add_current_account(session)
    for name, profile_type, age, avatar in _MEMBERS:
        profile = session.profiles.create(
            name, profile_type, date_of_birth=_born(age), avatar=avatar
        )
        # A new profile starts with a temporary password, which it must replace.
        temporary = session.profiles.reset_password(profile.id)
        member = client.family.login(_FAMILY, temporary, profile.id)
        member.change_password(temporary, _PASSWORD)
        if profile_type == "adult":
            _add_savings_account(member)


def _add_institutions(session: FamilySession) -> None:
    """Add a couple of the family's own banks and companies. The session must be the admin's."""
    from penzo.countries import Country
    from penzo.institutions import InstitutionKind

    session.institutions.create("Penzo", InstitutionKind.BANK, country=Country.GB)
    session.institutions.create(
        "Riverside Credit Union", InstitutionKind.BUILDING_SOCIETY, country=Country.US
    )


def _add_current_account(session: FamilySession) -> None:
    """Give the signed-in profile a sample UK current account."""
    from penzo.accounts import CurrentAccount
    from penzo.countries import Country
    from penzo.institutions import Institution
    from penzo.money import Currency

    session.accounts.create(
        CurrentAccount(
            "Everyday",
            Currency.GBP,
            Institution.MONZO,
            country=Country.GB,
            sort_code="04-00-04",
            account_number="12345678",
        )
    )


def _add_savings_account(session: FamilySession) -> None:
    """Give the signed-in profile a sample Indian savings account."""
    from penzo.accounts import SavingsAccount
    from penzo.countries import Country
    from penzo.institutions import Institution
    from penzo.money import Currency

    session.accounts.create(
        SavingsAccount(
            "Rainy day",
            Currency.INR,
            Institution.HDFC,
            country=Country.IN,
            ifsc="HDFC0001234",
            account_number="50100123456789",
        )
    )


def _born(age: int) -> date:
    """Return 1 January of the year that makes someone ``age`` years old."""
    from datetime import date

    return date(date.today().year - age, 1, 1)


def _sign_in_hint() -> str:
    """Say how to sign in to the sample data."""
    names = ", ".join((_ADMIN, *(member[0] for member in _MEMBERS)))
    return f"Demo sign-in: family '{_FAMILY}', profiles {names}, password '{_PASSWORD}'."
