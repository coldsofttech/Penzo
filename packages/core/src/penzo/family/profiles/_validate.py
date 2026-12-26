from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ._model import ProfileType, TaxRegion

__all__: list[str] = []

_ADULT_AGE = 18
_EARLIEST_YEAR = 1900


def _age(born: date, on: date) -> int:
    """Return the age in whole years on a date."""
    from ._errors import ProfileError

    if on < born:
        raise ProfileError("The date is before the date of birth.")
    return on.year - born.year - ((on.month, on.day) < (born.month, born.day))


def _clean_profile_name(name: object) -> str:
    """Clean a profile name by the same rules as a family name."""
    from penzo.family._errors import FamilyError
    from penzo.family._validate import _clean_name

    from ._errors import ProfileError

    try:
        return _clean_name(name)
    except FamilyError as error:
        raise ProfileError(str(error)) from None


def _check_choice(value: object, choices: type[ProfileType] | type[TaxRegion], label: str) -> str:
    """Return the stored form of a choice.

    Raises:
        ProfileError: If the value is not one of the choices.
    """
    from ._errors import ProfileError

    try:
        return choices(str(value)).value
    except ValueError:
        allowed = ", ".join(choice.value for choice in choices)
        raise ProfileError(f"{label} must be one of: {allowed}.") from None


def _check_avatar(avatar: object) -> str:
    """Return the avatar when it is one of the built-in ones."""
    from ._errors import ProfileError
    from ._model import Avatar

    try:
        return Avatar(str(avatar)).value
    except ValueError:
        raise ProfileError("Unknown avatar.") from None


def _check_date_of_birth(born: object, profile_type: str) -> date:
    """Check a date of birth against the profile type, as of today.

    Raises:
        ProfileError: If it is missing, impossible, or does not fit the type.
    """
    from datetime import date, datetime

    from ._errors import ProfileError

    junior = profile_type == "junior"
    if born is None:
        raise ProfileError("A date of birth is needed, to apply age rules.")
    if not isinstance(born, date) or isinstance(born, datetime):
        raise ProfileError("The date of birth must be a date.")
    today = date.today()
    if born > today or born.year < _EARLIEST_YEAR:
        raise ProfileError("The date of birth is not possible.")
    if junior != (_age(born, today) < _ADULT_AGE):
        raise ProfileError("A junior is under 18 and an adult is 18 or over.")
    return born
