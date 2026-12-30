"""Choose where to save first, then export in the background."""

from __future__ import annotations

from collections.abc import Callable

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import ValidationError

from penzo_api._deps import _ClientDep, _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.schemas.v1._exports._models import _ExportJob, _ExportRequest, _ExportStarted

__all__: list[str] = []


def _build_router(choose: Callable[[Request, str], str | None]) -> APIRouter:
    """Return the job routes. ``choose`` asks the person where to save.

    It returns ``None`` when they cancel, and raises ``LookupError`` when it cannot ask.
    """
    from ._jobs import _Jobs

    jobs = _Jobs()
    router = APIRouter(prefix="/v1/exports/jobs", route_class=_CoreRoute, tags=["exports"])

    @router.post("")
    def start(
        body: _ExportRequest, request: Request, client: _ClientDep, signed_in: _SignedInDep
    ) -> _ExportStarted:
        from pathlib import Path

        from ._build import _prepare

        if jobs._running(signed_in.token):
            raise HTTPException(status.HTTP_409_CONFLICT, "An export is already running.")
        try:
            name, build = _prepare(body.kind, body.options, client, signed_in.session)
        except ValidationError:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "That export request cannot be used."
            ) from None
        try:
            chosen = choose(request, name)
        except LookupError:
            return _ExportStarted(available=False)
        if chosen is None:
            return _ExportStarted()
        path = Path(chosen)
        job_id = jobs._start(signed_in.token, path, signed_in.session, build)
        return _ExportStarted(id=job_id, file_name=path.name)

    @router.get("/{job_id}")
    def progress(job_id: str, signed_in: _SignedInDep) -> _ExportJob:
        job = jobs._get(job_id, signed_in.token)
        if job is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "There is no such export.")
        return _ExportJob(state=job.state, file_name=job.file_name, error=job.error)

    return router
