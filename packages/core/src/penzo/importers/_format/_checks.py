"""What a statement format's name and account type may be."""

from __future__ import annotations

__all__: list[str] = []


def _format_name(name: str) -> str:
    from penzo._config import _SETTINGS_FILE, _load_table

    from .._errors import StatementError

    longest = _load_table(_SETTINGS_FILE, "lengths")["format_name"]
    name = " ".join(name.split())
    if not 1 <= len(name) <= longest:
        raise StatementError(f"Give the format a name of up to {longest} characters.")
    return name


def _account_kind(account_type: str | None) -> str | None:
    from penzo.accounts import AccountType

    from .._errors import StatementError

    if not account_type:
        return None
    try:
        return AccountType(account_type).value
    except ValueError:
        raise StatementError("There is no such account type.") from None


def _check_file_type(file_type: str) -> None:
    from .._errors import StatementError

    if file_type not in ("csv", "pdf"):
        raise StatementError("There is no such file type.")
