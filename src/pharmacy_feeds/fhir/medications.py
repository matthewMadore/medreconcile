"""Finding of the drug in a FHIR resource."""

from typing import Any

from pharmacy_feeds.fhir.systems import NDC

CONTAINED = "#"


def find_ndc(resource: Any) -> str:
    """Return the NDC of the drug, or raise if it has none.

    The drug is written in place, or is a resource inside this one.
    """
    if "medicationCodeableConcept" in resource:
        concept = resource["medicationCodeableConcept"]
    else:
        concept = _find_contained(resource, resource["medicationReference"]["reference"])
    for coding in concept["coding"]:
        if coding.get("system") == NDC and coding["code"].strip():
            return str(coding["code"].strip())
    raise ValueError("the drug has no NDC")


def _find_contained(resource: Any, reference: str) -> Any:
    """Return the code of a drug inside the resource, or raise."""
    for item in resource.get("contained", []):
        if item["resourceType"] == "Medication" and reference == f"{CONTAINED}{item['id']}":
            return item["code"]
    raise ValueError("the drug is not in the resource")
