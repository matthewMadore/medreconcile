"""Classification of the patients."""

from pharmacy_feeds.enums import PiiKind
from pharmacy_feeds.fhir.systems import US_SSN

PATIENT_PATHS = {
    "resourceType": PiiKind.NONE,
    "id": PiiKind.IDENTIFIER,
    f"identifier[{US_SSN}].system": PiiKind.NONE,
    f"identifier[{US_SSN}].value": PiiKind.SSN,
    "name[].use": PiiKind.NONE,
    "name[].family": PiiKind.LAST_NAME,
    "name[].given[]": PiiKind.FIRST_NAME,
    "birthDate": PiiKind.BIRTH_DATE,
    "telecom[email].system": PiiKind.NONE,
    "telecom[email].value": PiiKind.EMAIL,
    "telecom[phone].system": PiiKind.NONE,
    "telecom[phone].value": PiiKind.PHONE,
    "address[].text": PiiKind.FREE_TEXT,
    "address[].postalCode": PiiKind.ZIP_CODE,
}
