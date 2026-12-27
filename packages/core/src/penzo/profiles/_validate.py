from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from ._model import ProfileType, TaxRegion

__all__: list[str] = []


def _age_rules() -> dict[str, int]:
    """Return ``adult_age`` and ``earliest_birth_year`` from the settings."""
    from penzo._config import _SETTINGS_FILE, _load_table

    return _load_table(_SETTINGS_FILE, "profiles")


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


def _check_avatar(avatar: object, added: list[str]) -> str:
    """Return the avatar when it is a built-in one, or one in ``added`` by the add-ons."""
    from ._errors import ProfileError
    from ._model import Avatar

    if str(avatar) in added:
        return str(avatar)
    try:
        return Avatar(str(avatar)).value
    except ValueError:
        raise ProfileError("Unknown avatar.") from None


def _check_avatar_plan(avatar: str, locked: list[str]) -> None:
    """Refuse a new choice of an avatar the plan leaves out."""
    if avatar in locked:
        from ._errors import ProfileLimitError

        raise ProfileLimitError("This avatar needs Pro.")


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
    rules = _age_rules()
    adult_age = rules["adult_age"]
    if born > today or born.year < rules["earliest_birth_year"]:
        raise ProfileError("The date of birth is not possible.")
    if junior != (_age(born, today) < adult_age):
        raise ProfileError(f"A junior is under {adult_age} and an adult is {adult_age} or over.")
    return born
