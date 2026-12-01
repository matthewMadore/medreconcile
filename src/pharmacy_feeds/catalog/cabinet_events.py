"""Classification of the cabinet's events."""

from pharmacy_feeds.enums import PiiKind

CABINET_FIELDS = {
    "event_id": PiiKind.IDENTIFIER,
    "patient_id": PiiKind.IDENTIFIER,
    "staff_id": PiiKind.IDENTIFIER,
    "unit": PiiKind.NONE,
    "ndc": PiiKind.NONE,
    "action": PiiKind.NONE,
    "amount_mg": PiiKind.NONE,
    "at": PiiKind.MOMENT,
    "witness_id": PiiKind.IDENTIFIER,
}
