"""The shipped Transfers categories' ids."""

from __future__ import annotations

__all__: list[str] = []


def _own_accounts_category() -> str:
    from penzo.categories._rows._seed import _key_id

    return _key_id("transfers.between_my_accounts")


def _family_category() -> str:
    from penzo.categories._rows._seed import _key_id

    return _key_id("transfers.between_family_accounts")


def _others_category() -> str:
    from penzo.categories._rows._seed import _key_id

    return _key_id("transfers.with_others")


def _card_category() -> str:
    from penzo.categories._rows._seed import _key_id

    return _key_id("transfers.card_payments")


def _fee_category() -> str:
    from penzo.categories._rows._seed import _key_id

    return _key_id("transfers.fx_fee")
