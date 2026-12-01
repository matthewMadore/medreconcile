"""Reading of FHIR quantities."""

from decimal import Decimal
from typing import Any

from pharmacy_feeds.fhir.systems import UCUM

MG_PER_UNIT = {"mg": Decimal(1), "g": Decimal(1000), "ug": Decimal("0.001")}


def read_mg(quantity: Any) -> Decimal:
    """Return the milligrams, or raise if it is in another unit."""
    value = quantity["value"]
    if isinstance(value, bool) or not isinstance(value, int | Decimal):
        raise ValueError("the amount is not a number")
    if quantity.get("system") != UCUM:
        raise ValueError("the unit is not a UCUM unit")
    return Decimal(value) * MG_PER_UNIT[quantity["code"]]
