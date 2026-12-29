"""What add-ons share when one action covers many entries."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

__all__: list[str] = []

_MOST = 500


def _invalid(message: str) -> ValueError:
    """An error the API answers as a bad request."""
    from penzo.categories._errors import CategoryError

    return CategoryError(message)


def _chosen(arguments: dict[str, Any], key: str = "ids") -> list[str]:
    """Return the entries an action was given, without repeats."""
    given = arguments.get(key)
    if (
        not isinstance(given, list)
        or not 0 < len(given) <= _MOST
        or not all(isinstance(each, str) for each in given)
    ):
        raise _invalid(f"{key} must list 1 to {_MOST} entries.")
    return list(dict.fromkeys(given))


def _text(arguments: dict[str, Any], key: str) -> str:
    given = arguments.get(key)
    if not isinstance(given, str):
        raise _invalid(f"{key} is required.")
    return given


def _for_each(items: list[str], act: Callable[[str], object]) -> dict[str, Any]:
    """Do ``act`` for each item. One refused does not stop the others."""
    from penzo.categories._errors import CategoryError
    from penzo.institutions._errors import InstitutionError

    done: list[str] = []
    failed: list[dict[str, str]] = []
    for item in items:
        try:
            act(item)
        except (CategoryError, InstitutionError) as error:
            failed.append({"item": item, "message": str(error)})
        else:
            done.append(item)
    return {"done": done, "failed": failed}
