"""Choices about the window that outlive a run, kept in ``desktop.json`` in the data folder.

The page cannot keep them itself: the webview is private and drops browser storage on close.
Each profile has its own choices. The last theme chosen is also kept for the sign-in screen.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path


def _setting(name: str) -> Any:
    from penzo_desktop._settings import _PREFERENCES

    return _PREFERENCES[name]


def _preferences_file() -> Path:
    from penzo._db._paths import _default_data_dir
    from penzo_api import get_settings

    return (get_settings().data_dir or _default_data_dir()) / str(_setting("file_name"))


def _read_all() -> dict[str, object]:
    """Return everything saved, or nothing when the file is missing or unusable."""
    import json

    try:
        saved = json.loads(_preferences_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return saved if isinstance(saved, dict) else {}


def _section(saved: object, name: str) -> dict[str, object]:
    found = saved.get(name) if isinstance(saved, dict) else None
    return found if isinstance(found, dict) else {}


def _check_profile(profile: object) -> None:
    if not isinstance(profile, str) or not 0 < len(profile) <= _setting("profile_id_length"):
        raise ValueError("Unknown profile")


def _read(name: str, profile: str | None) -> object:
    if profile is None:
        return None
    _check_profile(profile)
    return _section(_section(_read_all(), "profiles"), profile).get(name)


def _save(name: str, value: object, profile: str | None) -> None:
    """Save one choice and keep the others."""
    import json

    saved = _read_all()
    if profile is None:
        saved[name] = value
    else:
        _check_profile(profile)
        profiles = _section(saved, "profiles")
        if profile not in profiles and len(profiles) >= _setting("profile_limit"):
            raise ValueError("Too many profiles")
        profiles[profile] = {**_section(profiles, profile), name: value}
        saved["profiles"] = profiles
    path = _preferences_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(saved, indent=2), encoding="utf-8")


def _one_of(value: object, choices: list[str]) -> str | None:
    return next((known for known in choices if known == value), None)


def _read_theme(profile: str | None = None) -> str:
    """Return the profile's theme, else the last one chosen, else the first."""
    themes = _setting("themes")
    own = _one_of(_read("theme", profile), themes)
    return own or _one_of(_read_all().get("theme"), themes) or str(themes[0])


def _save_theme(theme: str, profile: str | None = None) -> None:
    """Save the theme for the profile and for the sign-in screen.

    Raises:
        ValueError: If the theme or the profile is not usable.
    """
    if theme not in _setting("themes"):
        raise ValueError("Unknown theme")
    if profile is not None:
        _save("theme", theme, profile)
    _save("theme", theme, None)


def _read_rail_expanded(profile: str | None = None) -> bool:
    """Return whether the profile left the menu expanded. It starts collapsed."""
    return _read("rail_expanded", profile) is True


def _save_rail_expanded(expanded: bool, profile: str | None = None) -> None:
    """Save whether the menu is expanded.

    Raises:
        ValueError: If the value is not a boolean or the profile is not usable.
    """
    if not isinstance(expanded, bool):
        raise ValueError("Expanded must be true or false")
    _save("rail_expanded", expanded, profile)


def _read_accounts_view(profile: str | None = None) -> str:
    """Return how the profile lists accounts: rows unless cards were chosen."""
    views = _setting("accounts_views")
    return _one_of(_read("accounts_view", profile), views) or str(views[0])


def _save_accounts_view(view: str, profile: str | None = None) -> None:
    """Save how accounts are listed.

    Raises:
        ValueError: If the view or the profile is not usable.
    """
    if view not in _setting("accounts_views"):
        raise ValueError("Unknown accounts view")
    _save("accounts_view", view, profile)


def _read_accounts_scope(profile: str | None = None) -> str:
    """Return whose accounts the profile lists: its own unless all were chosen."""
    scopes = _setting("accounts_scopes")
    return _one_of(_read("accounts_scope", profile), scopes) or str(scopes[0])


def _save_accounts_scope(scope: str, profile: str | None = None) -> None:
    """Save whose accounts are listed.

    Raises:
        ValueError: If the scope or the profile is not usable.
    """
    if scope not in _setting("accounts_scopes"):
        raise ValueError("Unknown accounts scope")
    _save("accounts_scope", scope, profile)
