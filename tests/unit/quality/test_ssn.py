"""Tests of is_valid_ssn."""

import pytest

from pharmacy_feeds.quality.ssn import is_valid_ssn


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("123-45-6789", True),
        ("123456789", True),
        ("899-99-9999", True),
        ("000-45-6789", False),
        ("666-45-6789", False),
        ("900-45-6789", False),
        ("123-00-6789", False),
        ("123-45-0000", False),
        ("123-45-678", False),
        ("123-45-67890", False),
        ("", False),
    ],
)
def test_is_valid_ssn(value: str, expected: bool) -> None:
    assert is_valid_ssn(value) is expected
