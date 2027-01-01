"""The sample data of ``--demo data``, read from a JSON file."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

# For each kind of object: its required fields, then its optional ones, with their JSON types.
_Fields = tuple[dict[str, type], dict[str, type]]
_DATA: _Fields = (
    {"family": str, "password": str, "admin": dict},
    {
        "license": str,
        "members": list,
        "institutions": list,
        "categories": list,
        "merchants": list,
    },
)
_PROFILE: dict[str, type] = {"accounts": list, "rules": list, "regular_payments": list}
_ADMIN: _Fields = ({"name": str, "age": int}, _PROFILE)
_MEMBER: _Fields = ({"name": str, "type": str, "age": int}, {"avatar": str, **_PROFILE})
_RULE: _Fields = ({"text": str, "category": str}, {"subcategory": str})
_REGULAR: _Fields = (
    {
        "account": str,
        "name": str,
        "amount_minor": int,
        "frequency": str,
        "category": str,
        "day_of_month": int,
    },
    {"subcategory": str, "direction": str, "merchant": str},
)
_INSTITUTION: _Fields = ({"name": str, "kind": str}, {"country": str})
_CATEGORY: _Fields = ({"name": str}, {"type": str, "icon": str, "subcategories": list})
_SUBCATEGORY: _Fields = ({"name": str}, {"icon": str})
_MERCHANT: _Fields = (
    {"name": str, "category": str},
    {"subcategory": str, "type": str, "region": str},
)
_ACCOUNT: _Fields = (
    {"name": str, "type": str, "currency": str},
    {
        "institution": str,
        "country": str,
        "account_number": str,
        "sort_code": str,
        "ifsc": str,
        "routing_number": str,
        "card_ending": str,
        "email": str,
        "opening_balance_minor": int,
        "opening_date": str,
        "transactions": list,
    },
)


_TRANSACTION: _Fields = (
    {"description": str, "amount_minor": int},
    {
        "days_ago": int,
        "day_of_month": int,
        "months": int,
        "merchant": str,
        "category": str,
        "subcategory": str,
        "note": str,
    },
)


class _DemoDataError(Exception):
    """The demo data file cannot be read, or holds something that is not allowed."""


def _find_data_file(given: Path | None) -> Path | None:
    """Return the file given, or the default one of the current folder if there is one."""
    if given is not None:
        return given
    from pathlib import Path

    from penzo_desktop._settings import _DEMO_FILE

    default = Path(_DEMO_FILE)
    return default if default.is_file() else None


def _check(value: Any, fields: _Fields, where: str) -> None:
    """Check that ``value`` is an object with the right fields and types."""
    required, optional = fields
    if not isinstance(value, dict):
        raise _DemoDataError(f"{where} must be an object")
    missing = [name for name in required if name not in value]
    if missing:
        raise _DemoDataError(f"{where} needs {', '.join(map(repr, missing))}")
    types = {**required, **optional}
    for name, item in value.items():
        if name not in types:
            raise _DemoDataError(f"{where} has an unknown field {name!r}")
        # type() rather than isinstance(): true and false are not numbers here.
        if type(item) is not types[name]:
            raise _DemoDataError(f"{where}: {name!r} has the wrong type")


def _check_transaction(transaction: Any) -> None:
    _check(transaction, _TRANSACTION, "a transaction")
    monthly = "day_of_month" in transaction
    if monthly == ("days_ago" in transaction):
        raise _DemoDataError("a transaction needs either 'days_ago' or 'day_of_month'")
    if monthly and not 1 <= transaction["day_of_month"] <= 28:
        raise _DemoDataError("'day_of_month' must be from 1 to 28")
    if not monthly and ("months" in transaction or transaction["days_ago"] < 0):
        raise _DemoDataError("'days_ago' must not be negative, and takes no 'months'")
    if "subcategory" in transaction and "category" not in transaction:
        raise _DemoDataError("a 'subcategory' needs its 'category'")


def _check_data(data: Any) -> dict[str, Any]:
    _check(data, _DATA, "the file")
    for institution in data.get("institutions", []):
        _check(institution, _INSTITUTION, "an institution")
    for category in data.get("categories", []):
        _check(category, _CATEGORY, "a category")
        for sub in category.get("subcategories", []):
            _check(sub, _SUBCATEGORY, "a subcategory")
    for merchant in data.get("merchants", []):
        _check(merchant, _MERCHANT, "a merchant")
    _check(data["admin"], _ADMIN, "'admin'")
    members = data.get("members", [])
    for member in members:
        _check(member, _MEMBER, "a member")
    for profile in (data["admin"], *members):
        for rule in profile.get("rules", []):
            _check(rule, _RULE, "a rule")
        for payment in profile.get("regular_payments", []):
            _check(payment, _REGULAR, "a regular payment")
            if not 1 <= payment["day_of_month"] <= 28:
                raise _DemoDataError("'day_of_month' must be from 1 to 28")
        for account in profile.get("accounts", []):
            _check(account, _ACCOUNT, "an account")
            for transaction in account.get("transactions", []):
                _check_transaction(transaction)
    checked: dict[str, Any] = data
    return checked


def _read_data_file(path: Path) -> dict[str, Any]:
    """Return the sample data in the file."""
    import json

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise _DemoDataError(f"cannot read {path}: {exc.strerror}") from exc
    except ValueError as exc:
        raise _DemoDataError(f"{path} is not valid JSON: {exc}") from exc
    try:
        checked = _check_data(data)
    except _DemoDataError as exc:
        raise _DemoDataError(f"{path}: {exc}") from exc
    if "license" in checked:
        # Written relative to the data file, wherever the app is started from.
        checked["license"] = str(path.parent / checked["license"])
    return checked
