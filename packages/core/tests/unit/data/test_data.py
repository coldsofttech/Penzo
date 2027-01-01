from __future__ import annotations

from datetime import UTC, date, datetime, timedelta, timezone
from uuid import UUID

import pytest

from penzo.data import DataError
from penzo.data._helpers import new_id, parse_id, parse_statement_date, to_utc, utc_now


def test_new_id() -> None:
    """Test that new_id generates distinct UUID4 strings."""
    ids = {new_id() for _ in range(10)}
    assert len(ids) == 10
    for id_str in ids:
        UUID(id_str)  # Should not raise


def test_parse_id_roundtrip() -> None:
    """Test that parse_id works correctly with new_id output."""
    id_str = new_id()
    assert parse_id(id_str) == id_str


def test_parse_id_lowercase() -> None:
    """Test that parse_id lowercases uppercase UUIDs."""
    upper_uuid = "A1B2C3D4-E5F6-7890-ABCD-EF1234567890"
    assert parse_id(upper_uuid) == "a1b2c3d4-e5f6-7890-abcd-ef1234567890"


@pytest.mark.parametrize("invalid", ["nope", "", 5, None])
def test_parse_id_errors(invalid: object) -> None:
    """Test that parse_id raises DataError for invalid inputs."""
    with pytest.raises(DataError):
        parse_id(invalid)


def test_utc_now() -> None:
    """Test that utc_now returns timezone-aware UTC time."""
    now = utc_now()
    assert now.utcoffset() == timedelta(0)


def test_to_utc() -> None:
    """Test that to_utc converts timezone-aware datetime to UTC."""
    tz = timezone(timedelta(hours=2))
    dt = datetime(2026, 1, 5, 12, 0, tzinfo=tz)
    result = to_utc(dt)
    expected = datetime(2026, 1, 5, 10, 0, tzinfo=UTC)
    assert result == expected


def test_to_utc_naive_datetime() -> None:
    """Test that to_utc raises DataError for naive datetime."""
    naive_dt = datetime(2026, 1, 5, 12, 0)
    with pytest.raises(DataError):
        to_utc(naive_dt)


def test_to_utc_invalid_input() -> None:
    """Test that to_utc raises DataError for invalid input."""
    with pytest.raises(DataError):
        to_utc("not a datetime")  # type: ignore[arg-type]


def test_parse_statement_date() -> None:
    """Test that parse_statement_date works correctly."""
    d = date(2026, 1, 5)
    # Should return the same object (identity)
    assert parse_statement_date(d) is d
    # Should parse ISO string
    assert parse_statement_date("2026-01-05") == date(2026, 1, 5)


@pytest.mark.parametrize(
    "invalid",
    [
        datetime(2026, 1, 5, 23, 30),  # datetime instead of date
        "05/01/2026",  # wrong format
        "",  # empty string
        20260105,  # integer
        None,  # None
    ],
)
def test_parse_statement_date_errors(invalid: object) -> None:
    """Test that parse_statement_date raises DataError for invalid inputs."""
    with pytest.raises(DataError):
        parse_statement_date(invalid)
