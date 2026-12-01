"""Classification of the staff list."""

from pharmacy_feeds.enums import PiiKind

STAFF_FIELDS = {
    "staff_id": PiiKind.IDENTIFIER,
    "first_name": PiiKind.FIRST_NAME,
    "last_name": PiiKind.LAST_NAME,
}
