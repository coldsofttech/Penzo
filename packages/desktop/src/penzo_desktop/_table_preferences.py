"""What each profile chose for the lists: table columns and how many entries a page shows."""

from __future__ import annotations

from penzo_desktop._preferences import _read, _save

# The accounts table's columns besides the name; the first few are shown until chosen.
_ACCOUNT_COLUMNS = (
    "institution",
    "country",
    "type",
    "currency",
    "balance",
    "number",
    "code",
    "card",
    "email",
    "added",
)
_DEFAULT_ACCOUNT_COLUMNS = _ACCOUNT_COLUMNS[:5]
_CATEGORY_COLUMNS = ("type", "source", "count")
_INSTITUTION_COLUMNS = ("kind", "country", "source")
_MERCHANT_COLUMNS = ("category", "type", "region", "source")
_DEFAULT_MERCHANT_COLUMNS = ("category", "type", "source")
_NOTIFICATION_COLUMNS = ("type", "details", "status", "added")
_PROFILE_COLUMNS = ("type", "status")
_TRANSACTION_COLUMNS = (
    "date",
    "merchant",
    "description",
    "category",
    "subcategory",
    "account",
    "note",
    "currency",
    "amount",
)
_DEFAULT_TRANSACTION_COLUMNS = ("date", "category", "account", "amount")
# The first is used until one is chosen.
_PAGE_SIZES = (10, 25, 50, 100)


def _read_columns(
    key: str, allowed: tuple[str, ...], default: tuple[str, ...], profile: str | None
) -> list[str]:
    saved = _read(key, profile)
    if not isinstance(saved, list):
        return list(default)
    return [column for column in allowed if column in saved]


def _save_columns(
    key: str, allowed: tuple[str, ...], columns: list[str], profile: str | None
) -> None:
    if not isinstance(columns, list) or any(column not in allowed for column in columns):
        raise ValueError("Unknown table column")
    _save(key, [column for column in allowed if column in columns], profile)


def _read_account_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's accounts table shows."""
    return _read_columns("account_columns", _ACCOUNT_COLUMNS, _DEFAULT_ACCOUNT_COLUMNS, profile)


def _save_account_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the accounts table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("account_columns", _ACCOUNT_COLUMNS, columns, profile)


def _read_category_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's categories table shows."""
    return _read_columns("category_columns", _CATEGORY_COLUMNS, _CATEGORY_COLUMNS, profile)


def _save_category_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the categories table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("category_columns", _CATEGORY_COLUMNS, columns, profile)


def _read_merchant_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's merchants table shows."""
    return _read_columns("merchant_columns", _MERCHANT_COLUMNS, _DEFAULT_MERCHANT_COLUMNS, profile)


def _save_merchant_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the merchants table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("merchant_columns", _MERCHANT_COLUMNS, columns, profile)


def _read_institution_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's banks and companies table shows."""
    return _read_columns("institution_columns", _INSTITUTION_COLUMNS, _INSTITUTION_COLUMNS, profile)


def _save_institution_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the banks and companies table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("institution_columns", _INSTITUTION_COLUMNS, columns, profile)


def _read_notification_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's notifications table shows."""
    return _read_columns(
        "notification_columns", _NOTIFICATION_COLUMNS, _NOTIFICATION_COLUMNS, profile
    )


def _save_notification_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the notifications table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("notification_columns", _NOTIFICATION_COLUMNS, columns, profile)


def _read_profile_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's profiles table shows."""
    return _read_columns("profile_columns", _PROFILE_COLUMNS, _PROFILE_COLUMNS, profile)


def _save_profile_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the profiles table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("profile_columns", _PROFILE_COLUMNS, columns, profile)


def _read_transaction_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's transactions table shows."""
    return _read_columns(
        "transaction_columns", _TRANSACTION_COLUMNS, _DEFAULT_TRANSACTION_COLUMNS, profile
    )


def _save_transaction_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the transactions table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("transaction_columns", _TRANSACTION_COLUMNS, columns, profile)


def _read_page_size(profile: str | None = None) -> int:
    """Return how many entries the profile's lists show on a page."""
    saved = _read("page_size", profile)
    return next((size for size in _PAGE_SIZES if size == saved), _PAGE_SIZES[0])


def _save_page_size(size: int, profile: str | None = None) -> None:
    """Save how many entries a page shows.

    Raises:
        ValueError: If the size or the profile is not usable.
    """
    if type(size) is not int or size not in _PAGE_SIZES:
        raise ValueError("Unknown page size")
    _save("page_size", size, profile)
