from typing import TYPE_CHECKING

import pytest

from penzo.money._currency import _exponent
from penzo.money._errors import MoneyError

if TYPE_CHECKING:
    pass  # Remove unused imports and empty block


def test_exponent_valid_codes() -> None:
    """Test _exponent with valid currency codes."""
    cases: list[tuple[str, int]] = [
        ("USD", 2),
        ("EUR", 2),
        ("JPY", 0),
        ("KWD", 3),
        ("CLF", 4),
    ]
    for code, expected in cases:
        assert _exponent(code) == expected


@pytest.mark.parametrize(
    "code",
    [
        "usd",
        "US",
        "XXXX",
        123,
        None,
        "ZZZ",
        "",
    ],
)
def test_exponent_invalid_codes(code: str | int | None) -> None:
    """Test _exponent raises MoneyError for invalid currency codes."""
    with pytest.raises(MoneyError):
        _exponent(code)  # type: ignore[arg-type]


def test_money_error_is_value_error_subclass() -> None:
    """Test that MoneyError is a subclass of ValueError."""
    assert issubclass(MoneyError, ValueError)
