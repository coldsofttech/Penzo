from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from penzo.families import PlanUsage, TotalCurrencies
from penzo.transactions import TransactionLimitError

if TYPE_CHECKING:
    import penzo
    from penzo.families import FamilySession


def _steps(session: FamilySession) -> dict[str, bool]:
    return {step.key: step.done for step in session.getting_started().steps}


def _category(session: FamilySession) -> str:
    return next(each.id for each in session.categories.list() if each.parent_id is None)


def test_steps_are_ticked_from_the_data_and_stay_finished(session: FamilySession) -> None:
    assert _steps(session) == dict.fromkeys(("profiles", "account", "transaction", "review"), False)
    session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    account = session.accounts.create("Cash", "cash", "GBP")
    added = session.transactions.add(account.id, date.today(), -500, description="Tea")
    assert _steps(session) == {
        "profiles": True,
        "account": True,
        "transaction": True,
        "review": False,
    }

    session.transactions.update(added.id, note="Not a correction")
    assert _steps(session)["review"] is False
    session.transactions.update(added.id, merchant="Cafe")
    assert session.getting_started().finished
    session.transactions.delete(added.id)
    assert (session.getting_started().finished, _steps(session)) == (True, {})


def test_a_changed_category_is_a_review(session: FamilySession) -> None:
    account = session.accounts.create("Cash", "cash", "GBP")
    added = session.transactions.add(account.id, date.today(), -500, description="Zz")
    assert _steps(session)["review"] is False
    other = _category(session)
    session.transactions.update(added.id, category_id=other)
    assert _steps(session)["review"] is True


def test_others_have_no_profiles_step(c: penzo.Client, session: FamilySession) -> None:
    ravi = session.profiles.create("Ravi", "adult", date_of_birth=date(1990, 1, 1))
    temporary = session.profiles.reset_password(ravi.id)
    with c.families.login("Smith", temporary, ravi.id) as first:
        first.change_password(temporary, "another-password-1")
        assert list(_steps(first)) == ["account", "transaction", "review"]


def test_usage_counts_each_limit_of_the_plan(session: FamilySession) -> None:
    session.accounts.create("Main", "current", "GBP", institution="Monzo", country="GB")
    mine = session.categories.create("Mine")
    session.categories.create("Part", parent_id=mine.id)
    session.merchants.create("Corner", _category(session))

    usage = {each.key: each for each in session.plan_usage()}

    assert usage["families"] == PlanUsage("families", 1, 1)
    assert usage["adults"] == PlanUsage("adults", 1, 2)
    assert usage["juniors"] == PlanUsage("juniors", 0, 1)
    assert usage["current"] == PlanUsage("current", 1, 1)
    assert usage["savings"] == PlanUsage("savings", 0, 2)
    assert usage["credit"] == PlanUsage("credit", 0, 1)
    assert usage["categories"] == PlanUsage("categories", 1, 5)
    assert usage["subcategories"] == PlanUsage("subcategories", 1, 5)
    assert usage["merchants"] == PlanUsage("merchants", 1, 5)
    assert usage["institutions"] == PlanUsage("institutions", 0, 5)


def test_choosing_total_cards_needs_pro(session: FamilySession) -> None:
    session.accounts.create("Cash", "cash", "GBP")
    assert session.total_currencies() == TotalCurrencies(available=False)
    with pytest.raises(TransactionLimitError):
        session.set_hidden_total_currencies(["GBP"])
