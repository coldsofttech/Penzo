from __future__ import annotations

__all__: list[str] = []


def _nfc(text: str) -> str:
    """Return ``text`` in NFC, so the same characters match however they were typed."""
    import unicodedata

    return unicodedata.normalize("NFC", text)


def _clean_name(name: object) -> str:
    """Clean and validate a family name.

    Args:
        name: The name to clean.

    Returns:
        The cleaned name.

    Raises:
        FamilyError: If the name is not a string, is empty, too long,
            or contains control characters.
    """
    from penzo._config import _SETTINGS_FILE, _load_table

    from ._errors import FamilyError

    if not isinstance(name, str):
        raise FamilyError("Name must be a string.")

    name = _nfc(name.strip())
    if not name:
        raise FamilyError("Name cannot be empty.")

    if len(name) > _load_table(_SETTINGS_FILE, "lengths")["name"]:
        raise FamilyError("Name is too long.")

    if not name.isprintable():
        raise FamilyError("Name contains control characters.")

    return name


def _name_key(name: str) -> str:
    """Convert a name to a case-folded key for comparison.

    Args:
        name: The name to convert.

    Returns:
        The case-folded name.
    """
    return _nfc(name.casefold())


def _check_password(password: object) -> None:
    """Validate a password.

    Args:
        password: The password to validate.

    Raises:
        FamilyError: If the password is not a string, too short,
            or too long.
    """
    from penzo._config import _SETTINGS_FILE, _load_table

    from ._errors import FamilyError

    if not isinstance(password, str):
        raise FamilyError("Password must be a string.")

    password = _nfc(password)
    limits = _load_table(_SETTINGS_FILE, "passwords")
    if len(password) < limits["min_length"]:
        raise FamilyError("Password is too short.")

    if len(password) > limits["max_length"]:
        raise FamilyError("Password is too long.")
