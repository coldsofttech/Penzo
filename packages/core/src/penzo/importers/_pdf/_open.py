"""Opening a PDF and pulling the words out of its pages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

__all__: list[str] = []


def _is_pdf(data: bytes) -> bool:
    return data.startswith(b"%PDF-")


def _settings() -> dict[str, Any]:
    from ..._config import _IMPORTERS_FILE, _load_table

    return _load_table(_IMPORTERS_FILE, "pdf")


def _pages(
    data: bytes,
    password: str | None = None,
    *,
    progress: Callable[[int, int], None] | None = None,
    cancelled: Callable[[], bool] | None = None,
    sizes: list[tuple[float, float]] | None = None,
) -> list[list[dict[str, Any]]]:
    """Return each page's words with their positions.

    When ``sizes`` is given, each page's width and height are added to it.

    Raises:
        PasswordRequiredError: If the file is locked and the password does not open it.
        ImportCancelledError: If cancelled.
        StatementError: If the file is too large, damaged or a scanned image.
    """
    import io

    import pdfplumber

    from .._errors import ImportCancelledError, StatementError

    limits = _settings()
    if len(data) > limits["max_bytes"]:
        raise StatementError(f"The file is larger than {limits['max_bytes'] // (1024 * 1024)} MB.")
    found: list[list[dict[str, Any]]] = []
    words = 0
    try:
        with pdfplumber.open(io.BytesIO(data), password=password or "") as document:
            total = len(document.pages)
            if total > limits["max_pages"]:
                raise StatementError(f"The file has more than {limits['max_pages']} pages.")
            for number, page in enumerate(document.pages, start=1):
                if cancelled is not None and cancelled():
                    raise ImportCancelledError("The import was cancelled. Nothing was saved.")
                found.append(page.extract_words(x_tolerance=1.5, y_tolerance=3))
                if sizes is not None:
                    sizes.append((float(page.width), float(page.height)))
                page.close()
                words += len(found[-1])
                if words > limits["max_words"]:
                    raise StatementError("The file has too much text to be a statement.")
                if progress is not None:
                    progress(number, total)
    except StatementError:
        raise
    except Exception as exc:
        # The parser raises many types for damaged files; none of their messages are safe to show.
        raise _problem(exc, password) from None
    if words < limits["min_words"]:
        raise StatementError(
            "This PDF is a scanned image, which cannot be read. Download the statement "
            "from your bank as a digital PDF or CSV."
        )
    return found


def _problem(exc: Exception, password: str | None) -> Exception:
    """Return the error to show for one the PDF parser raised."""
    from pdfminer.pdfdocument import PDFPasswordIncorrect

    from .._errors import PasswordRequiredError, StatementError

    causes = (exc, exc.__context__, *exc.args)
    if any(isinstance(cause, PDFPasswordIncorrect) for cause in causes):
        return PasswordRequiredError(
            "That password did not open the file." if password else "This PDF needs a password."
        )
    return StatementError("The file is not a valid PDF file.")
