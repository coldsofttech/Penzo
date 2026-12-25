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
    from ._errors import FamilyError

    if not isinstance(name, str):
        raise FamilyError("Name must be a string.")

    name = _nfc(name.strip())
    if not name:
        raise FamilyError("Name cannot be empty.")

    if len(name) > 60:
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
    from ._errors import FamilyError

    if not isinstance(password, str):
        raise FamilyError("Password must be a string.")

    password = _nfc(password)
    if len(password) < 12:
        raise FamilyError("Password is too short.")

    if len(password) > 1024:
        raise FamilyError("Password is too long.")
