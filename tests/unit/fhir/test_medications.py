"""Tests of find_ndc."""

from typing import Any

import pytest

from pharmacy_feeds.fhir.medications import find_ndc
from pharmacy_feeds.fhir.systems import NDC

RXNORM = {"system": "http://www.nlm.nih.gov/research/umls/rxnorm", "code": "308047"}
CODE = {"coding": [RXNORM, {"system": NDC, "code": "N1"}]}
DRUG = {"resourceType": "Medication", "id": "m1", "code": CODE}


@pytest.mark.parametrize(
    "resource",
    [
        {"medicationCodeableConcept": CODE},
        {"medicationReference": {"reference": "#m1"}, "contained": [DRUG]},
    ],
)
def test_find_ndc(resource: dict[str, Any]) -> None:
    assert find_ndc(resource) == "N1"


@pytest.mark.parametrize(
    "resource",
    [
        {"medicationCodeableConcept": {"coding": [RXNORM]}},
        {"medicationCodeableConcept": {"coding": [{"system": NDC, "code": " "}]}},
        {"medicationReference": {"reference": "#m2"}, "contained": [DRUG]},
        {"medicationReference": {"reference": "Medication/m1"}},
    ],
)
def test_find_ndc_refuses(resource: dict[str, Any]) -> None:
    with pytest.raises(ValueError):
        find_ndc(resource)
