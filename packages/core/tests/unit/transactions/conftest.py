from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from penzo.accounts import Account
    from penzo.family import FamilySession


@pytest.fixture
def account(session: FamilySession) -> Account:
    return session.accounts.create("Cash", "cash", "GBP")


@pytest.fixture
def pro(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stand in for an add-on that unlocks the bulk change."""

    class _Addon:
        def family_limit(self) -> int:
            return 1

        def bulk_category_change(self) -> bool:
            return True

    monkeypatch.setattr("penzo.addons._discover._load_addons", lambda _host: [_Addon()])
