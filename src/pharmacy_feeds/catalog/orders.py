"""Classification of the orders."""

from pharmacy_feeds.enums import PiiKind
from pharmacy_feeds.fhir.systems import NDC

DRUG = f"medicationCodeableConcept.coding[{NDC}]"
REPEAT = "dosageInstruction[].timing.repeat"
DOSE = "dosageInstruction[].doseAndRate[].doseQuantity"
ORDER_PATHS = {
    "resourceType": PiiKind.NONE,
    "id": PiiKind.IDENTIFIER,
    "status": PiiKind.NONE,
    "intent": PiiKind.NONE,
    f"{DRUG}.system": PiiKind.NONE,
    f"{DRUG}.code": PiiKind.NONE,
    f"{DRUG}.display": PiiKind.NONE,
    "subject.reference": PiiKind.REFERENCE,
    "authoredOn": PiiKind.MOMENT,
    "dosageInstruction[].asNeededBoolean": PiiKind.NONE,
    f"{REPEAT}.boundsPeriod.start": PiiKind.MOMENT,
    f"{REPEAT}.boundsPeriod.end": PiiKind.MOMENT,
    f"{REPEAT}.frequency": PiiKind.NONE,
    f"{REPEAT}.period": PiiKind.NONE,
    f"{REPEAT}.periodUnit": PiiKind.NONE,
    f"{DOSE}.value": PiiKind.NONE,
    f"{DOSE}.unit": PiiKind.NONE,
    f"{DOSE}.system": PiiKind.NONE,
    f"{DOSE}.code": PiiKind.NONE,
}
