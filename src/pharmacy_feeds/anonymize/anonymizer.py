"""Keyed replacement of personal information.

The same value always gets the same replacement, so records still join.
Replacements cannot be reversed without the key, and no list of
originals is kept.
"""

from collections.abc import Callable
from datetime import date, datetime, timedelta

from pharmacy_feeds.anonymize.fake_names import FIRST_NAMES, LAST_NAMES
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.enums import PiiKind
from pharmacy_feeds.fhir.references import split_reference

MIN_IDENTIFIER_LENGTH = 11
MAX_SHIFT_DAYS = 180
# Moments of all feeds move together, or stays and events would
# not join.
EVERYONE = "everyone"
REFERENCE_TYPES = {"", "Patient", "Practitioner"}
COMMON_DOMAINS = frozenset({"gmail.com", "yahoo.com", "outlook.com", "icloud.com"})
OTHER_DOMAIN = "example.com"
EMAIL_TOKEN_LENGTH = 16
REMOVED = "[removed]"
# ZIP prefixes with 20,000 people or fewer, from HHS guidance.
SMALL_ZIP_PREFIXES = frozenset(
    "036 059 063 102 203 556 692 790 821 823 830 831 878 879 884 890 893".split()
)


class Anonymizer:
    """Replaces personal information, one value at a time."""

    def __init__(self, keyed_hash: KeyedHash) -> None:
        """Set the keyed hash that decides every replacement."""
        self._hash = keyed_hash

    def replace(self, kind: PiiKind, value: str, person: str) -> str:
        """Return the replacement for one value."""
        if not value.strip():
            return value
        handlers: dict[PiiKind, Callable[[], str]] = {
            PiiKind.NONE: lambda: value,
            PiiKind.IDENTIFIER: lambda: self._replace_identifier(value),
            PiiKind.REFERENCE: lambda: self._replace_reference(value),
            PiiKind.FIRST_NAME: lambda: self._replace_name(value, FIRST_NAMES),
            PiiKind.LAST_NAME: lambda: self._replace_name(value, LAST_NAMES),
            PiiKind.SSN: lambda: self._replace_ssn(value),
            PiiKind.EMAIL: lambda: self._replace_email(value),
            PiiKind.PHONE: lambda: self._replace_phone(value),
            PiiKind.ZIP_CODE: lambda: generalize_zip(value),
            PiiKind.BIRTH_DATE: lambda: self._shift_date(value, person),
            PiiKind.MOMENT: lambda: self._shift_moment(value),
            PiiKind.FREE_TEXT: lambda: REMOVED,
        }
        return handlers[kind]()

    def _replace_identifier(self, value: str) -> str:
        """Return letters and digits of the same length."""
        if len(value) < MIN_IDENTIFIER_LENGTH:
            raise ValueError("short identifiers could collide after replacement")
        return self._hash.token("identifier", value, len(value))

    def _replace_reference(self, value: str) -> str:
        """Return a reference to the replaced ID, without an address."""
        kind, identifier = split_reference(value)
        if kind not in REFERENCE_TYPES:
            raise ValueError("a reference to an unknown type")
        replaced = self._replace_identifier(identifier)
        return f"{kind}/{replaced}" if kind else replaced

    def _replace_name(self, value: str, names: tuple[str, ...]) -> str:
        """Return a different invented name."""
        others = [name for name in names if name.lower() != value.strip().lower()]
        return others[self._hash.number("name", value.strip().lower(), len(others))]

    def _replace_ssn(self, value: str) -> str:
        """Return a number starting with 9, which is never issued."""
        digits = f"{self._hash.number('ssn', value, 10**8):08}"
        return f"9{digits[:2]}-{digits[2:4]}-{digits[4:]}"

    def _replace_email(self, value: str) -> str:
        """Return an address that keeps only common domains."""
        local, _, domain = value.strip().lower().partition("@")
        kept = domain if domain in COMMON_DOMAINS else OTHER_DOMAIN
        return f"u{self._hash.token('email', local, EMAIL_TOKEN_LENGTH).lower()}@{kept}"

    def _replace_phone(self, value: str) -> str:
        """Return a number reserved for fiction."""
        return f"555-555-01{self._hash.number('phone', value, 100):02}"

    def _shift_date(self, value: str, person: str) -> str:
        """Move a birth date by the person's own number of days."""
        try:
            return (date.fromisoformat(value) + self._find_shift(person)).isoformat()
        except (OverflowError, ValueError):
            return REMOVED

    def _shift_moment(self, value: str) -> str:
        """Move a moment by the number of days used for everyone."""
        try:
            return (datetime.fromisoformat(value) + self._find_shift(EVERYONE)).isoformat()
        except (OverflowError, ValueError):
            return REMOVED

    def _find_shift(self, person: str) -> timedelta:
        """Return how far to move, which is never zero."""
        days = self._hash.number("shift", person, MAX_SHIFT_DAYS) + 1
        sign = 1 if self._hash.number("direction", person, 2) else -1
        return timedelta(days=sign * days)


def generalize_zip(value: str) -> str:
    """Keep three digits, or none where few people live."""
    prefix = value[:3]
    kept = "000" if prefix in SMALL_ZIP_PREFIXES else prefix
    return kept.ljust(len(value), "0")
