"""Rules for Social Security numbers."""

from pharmacy_feeds.pipeline.normalize import normalize_digits

LENGTH = 9
NEVER_ISSUED_AREAS = {"000", "666"}


def is_valid_ssn(value: str) -> bool:
    """Return whether a number could have been issued."""
    digits = normalize_digits(value)
    if len(digits) != LENGTH:
        return False
    area, group, serial = digits[:3], digits[3:5], digits[5:]
    is_area = area not in NEVER_ISSUED_AREAS and not area.startswith("9")
    return is_area and group != "00" and serial != "0000"
