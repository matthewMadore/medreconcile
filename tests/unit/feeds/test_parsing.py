"""Tests of parsing."""

from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation

import pytest

from pharmacy_feeds.feeds.parsing import (
    parse_amount,
    parse_moment,
    parse_optional_date,
    parse_optional_moment,
    require_text,
)

MOMENT = datetime(2026, 11, 28, 8, tzinfo=UTC)


@pytest.mark.parametrize("value", ["2026-11-28T08:00:00Z", "2026-11-28T00:00:00-08:00"])
def test_parse_moment(value: str) -> None:
    assert parse_moment(value) == MOMENT


@pytest.mark.parametrize("value", ["2026-11-28T08:00:00", "yesterday", ""])
def test_parse_moment_refuses(value: str) -> None:
    with pytest.raises(ValueError):
        parse_moment(value)


def test_parse_optional_moment() -> None:
    assert parse_optional_moment("2026-11-28T08:00:00Z") == MOMENT
    assert parse_optional_moment("") is None


def test_parse_amount() -> None:
    assert parse_amount("0.5") == Decimal("0.5")


@pytest.mark.parametrize("value", ["NaN", "Infinity"])
def test_parse_amount_refuses_what_is_not_a_number(value: str) -> None:
    with pytest.raises(ValueError):
        parse_amount(value)


def test_parse_amount_refuses_words() -> None:
    with pytest.raises(InvalidOperation):
        parse_amount("five")


def test_parse_optional_date() -> None:
    assert parse_optional_date("1980-01-02") == date(1980, 1, 2)
    assert parse_optional_date("") is None


def test_require_text() -> None:
    assert require_text(" a ") == "a"
    with pytest.raises(ValueError):
        require_text(" ")
