"""Classification of the doses."""

from pharmacy_feeds.enums import PiiKind
from pharmacy_feeds.fhir.systems import NDC

DRUG = f"medicationCodeableConcept.coding[{NDC}]"
ADMINISTRATION_PATHS = {
    "resourceType": PiiKind.NONE,
    "id": PiiKind.IDENTIFIER,
    "status": PiiKind.NONE,
    f"{DRUG}.system": PiiKind.NONE,
    f"{DRUG}.code": PiiKind.NONE,
    f"{DRUG}.display": PiiKind.NONE,
    "subject.reference": PiiKind.REFERENCE,
    "performer[].actor.reference": PiiKind.REFERENCE,
    "effectiveDateTime": PiiKind.MOMENT,
    "dosage.dose.value": PiiKind.NONE,
    "dosage.dose.unit": PiiKind.NONE,
    "dosage.dose.system": PiiKind.NONE,
    "dosage.dose.code": PiiKind.NONE,
}
