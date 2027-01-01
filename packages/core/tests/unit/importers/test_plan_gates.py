"""The Pro parts of statement import need a plan that includes them."""

from datetime import date

from penzo.families import FamilySession
from penzo.importers import ImportRow

_ROWS = [
    ImportRow(date(2026, 1, 1), "a", -100, 900, line=2),
    ImportRow(date(2026, 1, 2), "b", -100, 700, line=3),
]


class _Pro:
    def balance_warnings(self) -> bool:
        return True

    def multi_file_import(self) -> bool:
        return True


def test_locked_on_free(session: FamilySession) -> None:
    session._families._addons = []

    check = session.importers.check_balances(_ROWS)

    assert (check.status, check.line, check.difference_minor) == ("locked", None, None)


def test_warns_when_an_addon_unlocks_it(session: FamilySession) -> None:
    session._families._addons = [_Pro()]  # type: ignore[list-item]

    check = session.importers.check_balances(_ROWS)

    assert (check.status, check.line, check.difference_minor) == ("failed", 3, -100)


def test_one_file_at_a_time_on_free(session: FamilySession) -> None:
    session._families._addons = []
    assert session.importers.can_import_several() is False

    session._families._addons = [_Pro()]  # type: ignore[list-item]
    assert session.importers.can_import_several() is True
