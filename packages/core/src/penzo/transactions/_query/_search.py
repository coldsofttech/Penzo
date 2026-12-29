"""Turning search text into query conditions."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from penzo.families import FamilySession

__all__: list[str] = []

# What separates a category from its subcategory on screen, not something to look for.
_SEPARATORS = frozenset({"/", "·"})


def _search(text: str | None, currencies: list[str], family: FamilySession) -> list[Any]:
    """Return one condition for each word, every one of which must match somewhere."""
    from penzo._config import _LIMITS_FILE, _load_table

    from ._search_words import _month

    most = _load_table(_LIMITS_FILE, "most")["search_words"]
    words = [word for word in (text or "").split() if word not in _SEPARATORS][:most]
    if not words:
        return []
    from penzo.accounts import AccountType
    from penzo.accounts._validation._rules import _type_row
    from penzo.merchants._fields._types import _all_types

    account_types = {kind.value: str(_type_row(kind)["name"]) for kind in AccountType}
    merchant_types = {each.key: each.name for each in _all_types(family)}
    month_named = any(_month(word) for word in words)
    return [
        _word(
            word,
            currencies,
            family.profile_id,
            account_types=_keys(account_types, word),
            merchant_types=_keys(merchant_types, word),
            month_named=month_named,
        )
        for word in words
    ]


def _keys(names: dict[str, str], word: str) -> list[str]:
    """Return the keys whose names contain a word."""
    wanted = word.casefold()
    return [key for key, name in names.items() if wanted in name.casefold()]


def _word(
    word: str,
    currencies: list[str],
    owner: str,
    *,
    account_types: list[str],
    merchant_types: list[str],
    month_named: bool,
) -> Any:
    """Return the condition for one word, matching any of the things it can mean."""
    from sqlalchemy import and_, func, or_

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow, _TxnRow

    from ._search_words import _amounts_of, _date_of

    texts = (
        _TxnRow.description,
        _TxnRow.original_description,
        _TxnRow.merchant,
        _TxnLineRow.note,
        _TxnRow.currency,
    )
    found: list[Any] = [column.icontains(word, autoescape=True) for column in texts]
    found.append(_in_category(word))
    found.append(_in_account(word, account_types))
    if merchant_types:
        found.append(_of_merchant_type(merchant_types, owner))
    for currency, size in _amounts_of(word, currencies):
        found.append(and_(_TxnRow.currency == currency, func.abs(_TxnRow.amount_minor) == size))
    for parts in _date_of(word, month_named=month_named):
        found.append(and_(*(_date_part(name) == value for name, value in parts.items())))
    return or_(*found)


def _date_part(name: str) -> Any:
    from sqlalchemy import extract

    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    return extract(name, _TxnRow.date)


def _in_category(word: str) -> Any:
    """Match the name of a transaction's category or of the one above it."""
    from sqlalchemy import func, or_, select
    from sqlalchemy.orm import aliased

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnLineRow

    from ._filters import _uncategorised

    parent = aliased(_CategoryRow)
    within = (
        select(_CategoryRow.id)
        .outerjoin(parent, parent.id == _CategoryRow.parent_id)
        .where(
            or_(
                _CategoryRow.name.icontains(word, autoescape=True),
                parent.name.icontains(word, autoescape=True),
            )
        )
    )
    return func.coalesce(_TxnLineRow.category_id, _uncategorised()).in_(within)


def _in_account(word: str, types: list[str]) -> Any:
    """Match an account's name, bank, type or the name of the profile it belongs to."""
    from sqlalchemy import or_, select

    from penzo._db._vault_migrations._tables._ledger_tables import _AccountRow, _TxnRow
    from penzo._db._vault_migrations._tables._profile_tables import _ProfileRow

    within = (
        select(_AccountRow.id)
        .outerjoin(_ProfileRow, _ProfileRow.id == _AccountRow.profile_id)
        .where(
            or_(
                _AccountRow.name.icontains(word, autoescape=True),
                _AccountRow.institution.icontains(word, autoescape=True),
                _AccountRow.type.in_(types),
                _ProfileRow.name.icontains(word, autoescape=True),
            )
        )
    )
    return _TxnRow.account_id.in_(within)


def _of_merchant_type(types: list[str], owner: str) -> Any:
    """Match the merchants of these types that the profile can see."""
    from sqlalchemy import func, or_, select

    from penzo._db._vault_migrations._tables._category_tables import _MerchantRow
    from penzo._db._vault_migrations._tables._ledger_tables import _TxnRow

    names = select(func.lower(_MerchantRow.name)).where(
        _MerchantRow.type.in_(types),
        _MerchantRow.deleted_at.is_(None),
        or_(_MerchantRow.owner_id.is_(None), _MerchantRow.owner_id == owner),
    )
    return func.lower(_TxnRow.merchant).in_(names)
