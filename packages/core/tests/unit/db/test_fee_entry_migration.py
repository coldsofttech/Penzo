"""A fee stored on the sending side, before it had its own entry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import text

if TYPE_CHECKING:
    from penzo.family import FamilySession


def test_a_stored_fee_becomes_an_entry(session: FamilySession) -> None:
    account = session.accounts.create("Cash", "cash", "GBP")
    rupees = session.accounts.create("Rupees", "cash", "INR")
    from datetime import date

    sent = session.transactions.add(
        account.id,
        date(2026, 1, 2),
        -100_000,
        transfer_account_id=rupees.id,
        transfer_amount_minor=10_447_500,
    )
    _run(session, "downgrade", "0004")
    with session._sessions().begin() as store:
        store.execute(text("UPDATE txn SET fee_minor = 500 WHERE id = :id"), {"id": sent.id})

    _run(session, "upgrade", "head")

    kept = session.transactions.get(sent.id)
    entry = session.transactions.get(str(kept.fee_id))
    assert (kept.amount_minor, kept.transfer_fee_minor) == (-100_000, 500)
    assert (entry.amount_minor, entry.fee_of_id) == (-500, sent.id)
    assert entry.category_name == "Transfers / FX fee"


def _run(session: FamilySession, way: str, revision: str) -> None:
    from pathlib import Path

    from alembic import command
    from alembic.config import Config

    import penzo._db

    config = Config()
    scripts = Path(penzo._db.__file__).parent / "_vault_migrations"
    config.set_main_option("script_location", str(scripts))
    with session._engine.begin() as connection:
        config.attributes["connection"] = connection
        getattr(command, way)(config, revision)
