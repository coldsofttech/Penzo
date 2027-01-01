"""A throwaway data folder for ``--demo``, optionally filled with sample data."""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator
    from datetime import date
    from pathlib import Path
    from typing import Any

    from penzo import Client


@contextmanager
def _demo_data(data: dict[str, Any] | None = None) -> Generator[Path]:
    """Keep all data in a new temporary folder, and delete it on the way out.

    Families, settings, licence and preferences all live in the data folder, so nothing of the
    user's own is read or changed. A file still open is left behind for Windows to clean up.

    Args:
        data: Sample data, as read by ``_read_data_file``, to add before handing the folder
            over.

    Raises:
        _DemoDataError: If Penzo does not accept the sample data.
    """
    import os
    import shutil
    import tempfile
    from pathlib import Path

    from penzo_api import get_settings, logout_all

    from penzo_desktop._settings import _DEMO_DATA_DIR_VARIABLE, _DEMO_PREFIX

    folder = Path(tempfile.mkdtemp(prefix=_DEMO_PREFIX))
    before = os.environ.get(_DEMO_DATA_DIR_VARIABLE)
    os.environ[_DEMO_DATA_DIR_VARIABLE] = str(folder)
    get_settings.cache_clear()
    try:
        if data is not None:
            _seed(folder, data)
        yield folder
    finally:
        logout_all()
        if before is None:
            os.environ.pop(_DEMO_DATA_DIR_VARIABLE, None)
        else:
            os.environ[_DEMO_DATA_DIR_VARIABLE] = before
        get_settings.cache_clear()
        shutil.rmtree(folder, ignore_errors=True)


def _seed(folder: Path, data: dict[str, Any]) -> None:
    """Create the sample family in ``folder``. Profiles share one password."""
    import penzo

    from penzo_desktop._demo._file import _DemoDataError

    admin = data["admin"]
    # The licence goes in first: the plan decides what the rest may hold.
    if "license" in data:
        _install_license(folder, data["license"])
    try:
        with penzo.client(folder) as client:
            client.families.create(
                data["family"], data["password"], admin["name"], _born(admin["age"])
            )
            _add_contents(client, data)
    except (TypeError, ValueError) as exc:
        raise _DemoDataError(f"demo data: {exc}") from exc


def _install_license(folder: Path, path: str) -> None:
    from penzo_desktop._activate import _activate_license
    from penzo_desktop._demo._file import _DemoDataError

    activated, message = _activate_license(path, folder)
    if not activated:
        raise _DemoDataError(f"demo data, licence {path}: {message}")


def _add_contents(client: Client, data: dict[str, Any]) -> None:
    from penzo_desktop._demo._accounts import _add_accounts
    from penzo_desktop._demo._catalog import _add_catalog, _member_accounts
    from penzo_desktop._demo._plans import _add_plans

    family, password = data["family"], data["password"]
    session = client.families.login(family, password)
    # The admin's own banks and companies come first, so accounts can be held with them.
    held = {str(each.get("institution", "")).casefold() for each in _member_accounts(data)}
    for institution in data.get("institutions", []):
        name, kind = institution["name"], institution["kind"]
        country = institution.get("country")
        session.institutions.create(name, kind, country=country)
        # A member can only hold an account with one that is approved.
        if name.casefold() in held:
            session.institutions.approve(name, name, kind, country=country)
    _add_catalog(session, data)
    _add_accounts(session, data["admin"])
    _add_plans(client, session, data["admin"])
    for member in data.get("members", []):
        profile = session.profiles.create(
            member["name"],
            member["type"],
            date_of_birth=_born(member["age"]),
            avatar=member.get("avatar", "star"),
        )
        # A new profile starts with a temporary password, which it must replace.
        temporary = session.profiles.reset_password(profile.id)
        signed_in = client.families.login(family, temporary, profile.id)
        signed_in.change_password(temporary, password)
        _add_accounts(signed_in, member)
        _add_plans(client, signed_in, member)


def _born(age: int) -> date:
    """Return 1 January of the year that makes someone ``age`` years old."""
    from datetime import date

    return date(date.today().year - age, 1, 1)


def _sign_in_hint(data: dict[str, Any]) -> str:
    """Say how to sign in to the sample data."""
    names = ", ".join(each["name"] for each in (data["admin"], *data.get("members", [])))
    # The password is never shown: terminal output is often kept in logs.
    signs = f"family '{data['family']}', profiles {names}"
    return f"Demo sign-in: {signs}; password as in the data file."
