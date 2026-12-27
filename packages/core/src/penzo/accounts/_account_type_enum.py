"""``AccountType``, built from the account data.

``_account_type_enum.pyi`` lists the members for type checkers and editors. pre-commit regenerates
it with ``scripts/generate_stubs.py``.
"""

from __future__ import annotations

from penzo._config import _ACCOUNTS_FILE, _config_enum

__all__ = ["AccountType"]

AccountType = _config_enum("AccountType", _ACCOUNTS_FILE, "types", module=__name__)
AccountType.__doc__ = "What kind of account it is. ``CREDIT`` is a credit card or finance account."
