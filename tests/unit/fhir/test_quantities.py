"""Tests of read_mg."""

from decimal import Decimal
from typing import Any

import pytest

from pharmacy_feeds.fhir.quantities import read_mg
from pharmacy_feeds.fhir.systems import UCUM


def make(value: Any, code: str = "mg", system: str = UCUM) -> dict[str, Any]:
    """Return a quantity."""
    return {"value": value, "code": code, "system": system}


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [
        (make(5), "5"),
        (make(Decimal("2.5")), "2.5"),
        (make(Decimal("4.5"), "g"), "4500"),
        (make(50, "ug"), "0.05"),
    ],
)
def test_read_mg(quantity: dict[str, Any], expected: str) -> None:
    assert read_mg(quantity) == Decimal(expected)


@pytest.mark.parametrize("value", [True, "5", None, float("nan")])
def test_read_mg_refuses_what_is_not_a_number(value: object) -> None:
    with pytest.raises(ValueError, match="number"):
        read_mg(make(value))


def test_read_mg_refuses_other_units() -> None:
    with pytest.raises(KeyError):
        read_mg(make(1, "mL"))
    with pytest.raises(ValueError, match="UCUM"):
        read_mg(make(1, "TAB", "http://terminology.hl7.org/CodeSystem/v3-orderableDrugForm"))
