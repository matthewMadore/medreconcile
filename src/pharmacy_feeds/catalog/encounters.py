"""Classification of the stays."""

from pharmacy_feeds.enums import PiiKind

ENCOUNTER_FIELDS = {
    "encounter_id": PiiKind.IDENTIFIER,
    "patient_id": PiiKind.IDENTIFIER,
    "unit": PiiKind.NONE,
    "admitted_at": PiiKind.MOMENT,
    "discharged_at": PiiKind.MOMENT,
}
