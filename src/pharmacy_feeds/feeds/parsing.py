"""Parsing of values that are shared by feeds."""

from datetime import date, datetime
from decimal import Decimal


def parse_moment(value: str) -> datetime:
    """Parse a moment, which must say its offset."""
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        raise ValueError("the offset is missing")
    return moment


def parse_optional_moment(value: str | None) -> datetime | None:
    """Parse a moment that may be unknown."""
    return parse_moment(value) if value else None


def parse_amount(value: str) -> Decimal:
    """Parse an amount, refusing text such as NaN."""
    amount = Decimal(value)
    if not amount.is_finite():
        raise ValueError("the amount is not a number")
    return amount


def parse_optional_date(value: str | None) -> date | None:
    """Parse a date that may be unknown."""
    return date.fromisoformat(value) if value else None


def require_text(value: str) -> str:
    """Return the text without spaces, refusing an empty one."""
    text = value.strip()
    if not text:
        raise ValueError("a required value is empty")
    return text
