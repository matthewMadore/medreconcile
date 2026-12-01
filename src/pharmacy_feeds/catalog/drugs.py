"""Classification of the drug list."""

from pharmacy_feeds.enums import PiiKind

DRUG_FIELDS = {
    "ndc": PiiKind.NONE,
    "name": PiiKind.NONE,
    "is_controlled": PiiKind.NONE,
}
