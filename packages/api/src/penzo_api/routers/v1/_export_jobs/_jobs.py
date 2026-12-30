"""Build an export on a thread and write it where the person chose."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from penzo.families import FamilySession

__all__: list[str] = []


@dataclass
class _Job:
    owner: str
    file_name: str
    state: str = "running"
    error: str = ""


class _Jobs:
    """The exports of this process. Each profile's session runs one at a time."""

    def __init__(self) -> None:
        import threading

        self._lock = threading.Lock()
        self._found: dict[str, _Job] = {}

    def _get(self, job_id: str, owner: str) -> _Job | None:
        job = self._found.get(job_id)
        return job if job is not None and job.owner == owner else None

    def _running(self, owner: str) -> bool:
        return any(j.owner == owner and j.state == "running" for j in list(self._found.values()))

    def _start(
        self, owner: str, path: Path, session: FamilySession, build: Callable[[], bytes]
    ) -> str:
        import secrets
        import threading

        job_id = secrets.token_urlsafe(16)
        job = _Job(owner, path.name)
        with self._lock:
            # A finished export is only kept until the next one starts.
            self._found = {k: v for k, v in self._found.items() if v.state == "running"}
            self._found[job_id] = job
        # Not a daemon: closing the window waits, so no half-written file is left behind.
        threading.Thread(target=_work, args=(job, path, session, build)).start()
        return job_id


def _work(job: _Job, path: Path, session: FamilySession, build: Callable[[], bytes]) -> None:
    from penzo.families import NotAllowedError
    from penzo.transactions import TransactionError

    try:
        content = build()
        if session.logged_out:
            job.error = "You signed out before the export finished."
        else:
            _write(path, content)
    except (NotAllowedError, TransactionError) as exc:
        job.error = str(exc)
    except OSError:
        job.error = "The file could not be saved there. It may be open in another program."
    except Exception:
        import logging

        logging.getLogger(__name__).exception("An export failed")
        job.error = "The export could not be finished."
    _tell(session, job)
    # Set last, so whoever sees it finished also finds the notification.
    job.state = "failed" if job.error else "done"


def _tell(session: FamilySession, job: _Job) -> None:
    if session.logged_out:
        return
    try:
        session.notifications.add_export(job.file_name, job.error)
    except Exception:
        import logging

        logging.getLogger(__name__).exception("An export could not be notified")


def _write(path: Path, content: bytes) -> None:
    """Write the whole file or nothing: fill a temporary one beside it, then swap them."""
    import os
    import tempfile
    from pathlib import Path

    handle, name = tempfile.mkstemp(dir=path.parent, prefix=".penzo-", suffix=".part")
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(content)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)
