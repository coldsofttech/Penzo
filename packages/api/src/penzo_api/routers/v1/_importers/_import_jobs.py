"""Statement import in the background: start, follow and cancel."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from penzo_api._deps import _SignedInDep
from penzo_api._routing import _CoreRoute
from penzo_api.routers.v1._importers._files import (
    _bytes,
    _save_rows,
)
from penzo_api.routers.v1._importers._jobs import (
    _get_jobs,
    _Job,
    _Jobs,
)
from penzo_api.routers.v1._importers._read import (
    _read_staged,
)
from penzo_api.schemas.v1._importers._models import (
    _Commit,
    _JobStatus,
    _Read,
)

router = APIRouter(route_class=_CoreRoute, prefix="/importers/jobs", tags=["importers"])

_JobsDep = Annotated[_Jobs, Depends(_get_jobs)]


def _started(job: _Job | None) -> _JobStatus:
    if job is None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="An import is already running.")
    return _JobStatus.model_validate(job)


def _found(jobs: _Jobs, token: str, job_id: str) -> _Job:
    job = jobs._get(token, job_id)
    if job is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="There is no such import.")
    return job


@router.post("/read", status_code=202, summary="Read a statement in the background")
def start_read(body: _Read, signed_in: _SignedInDep, jobs: _JobsDep) -> _JobStatus:
    """The job's result is what ``/importers/read`` returns. Nothing is saved."""
    data = _bytes(body.content)

    def _work(job: _Job) -> BaseModel:
        from penzo.importers import ImportCancelledError

        staged = _read_staged(
            signed_in.session, body, data, progress=job._progress, cancelled=job._cancelled
        )
        if job._cancelled():
            raise ImportCancelledError("The import was cancelled. Nothing was saved.")
        return staged

    return _started(jobs._start(signed_in.token, signed_in.session, _work))


@router.post("/commit", status_code=202, summary="Save reviewed rows in the background")
def start_commit(body: _Commit, signed_in: _SignedInDep, jobs: _JobsDep) -> _JobStatus:
    """Save every row marked ``include``, or none of them if it fails or is cancelled."""

    def _work(job: _Job) -> BaseModel:
        return _save_rows(signed_in.session, body, progress=job._progress, cancelled=job._cancelled)

    return _started(jobs._start(signed_in.token, signed_in.session, _work))


@router.get("/{job_id}", summary="Follow an import")
def get_job(job_id: str, signed_in: _SignedInDep, jobs: _JobsDep) -> _JobStatus:
    """Only the login that started it can."""
    return _JobStatus.model_validate(_found(jobs, signed_in.token, job_id))


@router.delete("/{job_id}", summary="Cancel an import")
def cancel_job(job_id: str, signed_in: _SignedInDep, jobs: _JobsDep) -> _JobStatus:
    """Ask it to stop. Follow it to see whether it stopped or had already finished."""
    job = _found(jobs, signed_in.token, job_id)
    job._cancel()
    return _JobStatus.model_validate(job)
