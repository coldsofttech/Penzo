"""The request size limits."""

from penzo_api.security import is_upload


def test_only_statement_uploads_get_the_larger_limit() -> None:
    assert is_upload("/api/v1/importers/jobs/read")
    assert is_upload("/api/v1/importers/suggest")
    assert not is_upload("/api/v1/importers/commit")
    assert not is_upload("/api/v1/families/login")
