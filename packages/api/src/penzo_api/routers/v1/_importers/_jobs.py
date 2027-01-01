"""Statement imports that run in the background, one at a time for each login."""

from __future__ import annotations

import threading
from functools import lru_cache
from typing import TYPE_CHECKING

from penzo_api._state import _key

if TYPE_CHECKING:
    from collections.abc import Callable

    from penzo.families import FamilySession
    from pydantic import BaseModel


class _Job:
    """One import. ``state`` is running, done, failed or cancelled."""

    def __init__(self, session: FamilySession) -> None:
        from uuid import uuid4

        self.id = uuid4().hex
        self.state = "running"
        self.done = 0
        self.total = 0
        self.result: BaseModel | None = None
        self.error: str | None = None
        self._session = session
        self._stop = threading.Event()

    def _progress(self, done: int, total: int) -> None:
        self.done, self.total = done, total

    def _cancel(self) -> None:
        self._stop.set()

    def _cancelled(self) -> bool:
        """Whether to stop: cancel was asked for, or the person has logged out."""
        return self._stop.is_set() or self._session.logged_out

    def _run(self, work: Callable[[_Job], BaseModel]) -> None:
        from penzo.importers import ImportCancelledError

        from penzo_api._routing import _status_of

        try:
            self.result = work(self)
            state = "done"
        except ImportCancelledError:
            state = "cancelled"
        except Exception as exc:
            state = "failed"
            if _status_of(exc) is None:
                import logging

                # Only the type: the message could hold rows from the statement.
                logging.getLogger(__name__).error("Import failed: %s", type(exc).__name__)
                self.error = "The import failed."
            else:
                self.error = str(exc)
        # Set last, so a finished state always comes with its result or error.
        self.state = state


class _Jobs:
    """The latest import of each login."""

    def __init__(self) -> None:
        self._jobs: dict[str, _Job] = {}
        self._lock = threading.Lock()

    def _start(
        self, token: str, session: FamilySession, work: Callable[[_Job], BaseModel]
    ) -> _Job | None:
        """Start an import, or return None if this login already has one running."""
        key = _key(token)
        with self._lock:
            # Forget what logged out people imported.
            for other, job in list(self._jobs.items()):
                if job.state != "running" and job._session.logged_out:
                    del self._jobs[other]
            current = self._jobs.get(key)
            if current is not None and current.state == "running":
                return None
            job = self._jobs[key] = _Job(session)
        threading.Thread(target=job._run, args=(work,), daemon=True).start()
        return job

    def _get(self, token: str, job_id: str) -> _Job | None:
        with self._lock:
            job = self._jobs.get(_key(token))
        return job if job is not None and job.id == job_id else None


@lru_cache
def _get_jobs() -> _Jobs:
    return _Jobs()
