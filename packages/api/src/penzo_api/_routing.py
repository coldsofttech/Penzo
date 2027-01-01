"""Turn errors from penzo into problem responses.

It is done per route, not on the application, so it also applies when Cornea mounts the routes.
"""

from collections.abc import Callable, Coroutine
from typing import Any

from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from penzo.accounts import (
    AccountError,
    AccountLimitError,
    AccountNotFoundError,
    ReadOnlyAccountError,
)
from penzo.categories import (
    CategoryError,
    CategoryLimitError,
    CategoryNotFoundError,
    DuplicateCategoryError,
)
from penzo.data import DataError
from penzo.families import (
    DuplicateFamilyError,
    FamilyError,
    FamilyHasProfilesError,
    FamilyLimitError,
    FamilyLoggedOutError,
    InvalidCredentialsError,
    NotAllowedError,
    ReadOnlyFamilyError,
    TooManyAttemptsError,
)
from penzo.feed import FeedError, FeedUnavailableError
from penzo.importers import StatementError
from penzo.institutions import (
    DuplicateInstitutionError,
    InstitutionError,
    InstitutionLimitError,
    InstitutionNotFoundError,
)
from penzo.licensing import LicenseError, NoAddonsError
from penzo.notifications import NotificationNotFoundError
from penzo.profiles import (
    DuplicateProfileError,
    ProfileError,
    ProfileHasAccountsError,
    ProfileLimitError,
    ProfileNotFoundError,
    ReadOnlyProfileError,
)
from penzo.transactions import (
    LockedValueError,
    TransactionError,
    TransactionLimitError,
    TransactionNotFoundError,
)
from starlette.requests import Request
from starlette.responses import Response

from penzo_api.errors import problem, validation_problem

# The first match wins, so a subclass comes before its base.
_STATUS: tuple[tuple[type[Exception], int], ...] = (
    (InvalidCredentialsError, 401),
    (FamilyLoggedOutError, 401),
    (NotAllowedError, 403),
    (ReadOnlyFamilyError, 403),
    (ReadOnlyProfileError, 403),
    (FamilyLimitError, 403),
    (ProfileLimitError, 403),
    (ReadOnlyAccountError, 403),
    (AccountLimitError, 403),
    (TransactionLimitError, 403),
    (TransactionNotFoundError, 404),
    (LockedValueError, 409),
    (ProfileNotFoundError, 404),
    (AccountNotFoundError, 404),
    (InstitutionNotFoundError, 404),
    (NotificationNotFoundError, 404),
    (CategoryNotFoundError, 404),
    (CategoryLimitError, 403),
    (NoAddonsError, 409),
    (DuplicateCategoryError, 409),
    (DuplicateInstitutionError, 409),
    (InstitutionLimitError, 403),
    (DuplicateFamilyError, 409),
    (DuplicateProfileError, 409),
    (ProfileHasAccountsError, 409),
    (FamilyHasProfilesError, 409),
    (LicenseError, 422),
    (FeedUnavailableError, 503),
    (FeedError, 422),
    (FamilyError, 422),
    (ProfileError, 422),
    (AccountError, 422),
    (TransactionError, 422),
    (InstitutionError, 422),
    (CategoryError, 422),
    (DataError, 422),
    (StatementError, 422),
    (UnicodeError, 422),
)


def _status_of(exc: Exception) -> int | None:
    """Return the HTTP status of a penzo error, or None if it is not one."""
    return next((code for kind, code in _STATUS if isinstance(exc, kind)), None)


class _CoreRoute(APIRoute):
    """A route that reports penzo's errors and never lets its responses be cached."""

    def get_route_handler(self) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        handle = super().get_route_handler()

        async def _handle(request: Request) -> Response:
            response: Response
            try:
                response = await handle(request)
            except RequestValidationError as exc:
                response = validation_problem(exc)
            except TooManyAttemptsError as exc:
                response = problem(429, str(exc), headers={"Retry-After": str(exc.retry_after)})
            except Exception as exc:
                status = _status_of(exc)
                if status is None:
                    raise
                detail = "Invalid text." if isinstance(exc, UnicodeError) else str(exc)
                response = problem(status, detail)
            response.headers["Cache-Control"] = "no-store"
            return response

        return _handle
