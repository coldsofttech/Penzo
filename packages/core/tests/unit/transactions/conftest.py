from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.families import FamilySession


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Cash", "cash", "GBP")


@pytest.fixture
def linking(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for the add-ons that suggest transfers and link refunds."""

    class _Addon:
        def family_limit(self) -> int:
            return 1

        def transfer_suggestions(self) -> bool:
            return True

        def refund_links(self) -> bool:
            return True

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])
