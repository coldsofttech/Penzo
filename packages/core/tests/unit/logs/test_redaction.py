"""What is sensitive never reaches a log line."""

from __future__ import annotations

import json
import logging

import pytest

from penzo.logs._format import JsonFormatter
from penzo.logs._redact import _redact


@pytest.mark.parametrize(
    ("text", "secret"),
    [
        ("password=hunter2hunter2 failed", "hunter2"),
        ('{"recovery_key": "ABCD-EFGH-JKLM"}', "ABCD"),
        ("Authorization: Bearer abc.def.ghi", "abc.def"),
        ("GET /transactions?merchant=Tesco&min_amount=10", "Tesco"),
        ("sent to jane.doe@example.com", "jane.doe"),
        ("IBAN GB29 NWBK 6016 1331 9268 19", "NWBK"),
        ("sort code 12-34-56", "12-34-56"),
        ("card 4111 1111 1111 1111", "1111"),
        ("account 12345678", "12345678"),
        ("balance £1,234 today", "1,234"),
        ("paid 1,23,456.78 then", "456.78"),
        ("spent -45.10 there", "45.10"),
        (r"cannot open C:\Users\jane\penzo.db", "jane"),
        ("[SQL: insert] [parameters: ('Shop 7', 'Coffee')]", "Coffee"),
    ],
)
def test_sensitive_values_are_replaced(text: str, secret: str) -> None:
    assert secret not in _redact(text)


def test_ordinary_text_is_kept() -> None:
    text = "GET /api/v1/accounts/{account_id} 200 12ms; imported 1000 rows on 2026-12-31"

    assert _redact(text) == text


def test_an_error_is_logged_without_its_message() -> None:
    try:
        try:
            raise KeyError("Tesco Metro")
        except KeyError as cause:
            raise ValueError("Jane Doe owes 9 pounds") from cause
    except ValueError:
        record = logging.getLogger("penzo").makeRecord(
            "penzo", logging.ERROR, __file__, 1, "Failed for %s", ("a@b.co",), None
        )
        import sys

        record.exc_info = sys.exc_info()

    line = JsonFormatter().format(record)

    assert "Tesco" not in line
    assert "Jane" not in line
    assert "a@b.co" not in line
    assert [each["type"] for each in json.loads(line)["errors"]] == ["ValueError", "KeyError"]
