"""What each profile chose for the lists: table columns and how many entries a page shows."""

from __future__ import annotations

from ._window import _read, _save


def _read_columns(table: str, profile: str | None) -> list[str]:
    from penzo_desktop._settings import _TABLES

    columns = _TABLES[table]["columns"]
    saved = _read(f"{table}_columns", profile)
    if not isinstance(saved, list):
        return list(_TABLES[table].get("default", columns))
    return [column for column in columns if column in saved]


def _save_columns(table: str, chosen: list[str], profile: str | None) -> None:
    from penzo_desktop._settings import _TABLES

    columns = _TABLES[table]["columns"]
    if not isinstance(chosen, list) or any(column not in columns for column in chosen):
        raise ValueError("Unknown table column")
    _save(f"{table}_columns", [column for column in columns if column in chosen], profile)


def _read_account_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's accounts table shows."""
    return _read_columns("account", profile)


def _save_account_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the accounts table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("account", columns, profile)


def _read_category_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's categories table shows."""
    return _read_columns("category", profile)


def _save_category_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the categories table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("category", columns, profile)


def _read_merchant_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's merchants table shows."""
    return _read_columns("merchant", profile)


def _save_merchant_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the merchants table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("merchant", columns, profile)


def _read_institution_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's banks and companies table shows."""
    return _read_columns("institution", profile)


def _save_institution_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the banks and companies table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("institution", columns, profile)


def _read_notification_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's notifications table shows."""
    return _read_columns("notification", profile)


def _save_notification_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the notifications table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("notification", columns, profile)


def _read_profile_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's profiles table shows."""
    return _read_columns("profile", profile)


def _save_profile_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the profiles table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("profile", columns, profile)


def _read_transaction_columns(profile: str | None = None) -> list[str]:
    """Return the columns the profile's transactions table shows."""
    return _read_columns("transaction", profile)


def _save_transaction_columns(columns: list[str], profile: str | None = None) -> None:
    """Save which columns the transactions table shows.

    Raises:
        ValueError: If a column or the profile is not usable.
    """
    _save_columns("transaction", columns, profile)


def _read_page_size(profile: str | None = None) -> int:
    """Return how many entries the profile's lists show on a page."""
    from penzo_desktop._settings import _TABLES

    sizes: list[int] = _TABLES["page_sizes"]
    saved = _read("page_size", profile)
    return next((size for size in sizes if size == saved), sizes[0])


def _save_page_size(size: int, profile: str | None = None) -> None:
    """Save how many entries a page shows.

    Raises:
        ValueError: If the size or the profile is not usable.
    """
    from penzo_desktop._settings import _TABLES

    if type(size) is not int or size not in _TABLES["page_sizes"]:
        raise ValueError("Unknown page size")
    _save("page_size", size, profile)
