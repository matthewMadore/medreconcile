"""How firm an order is, in the words of FHIR."""

from enum import StrEnum


class OrderIntent(StrEnum):
    """How firm an order is, in the words of FHIR."""

    PROPOSAL = "proposal"
    PLAN = "plan"
    ORDER = "order"
    ORIGINAL_ORDER = "original-order"
    REFLEX_ORDER = "reflex-order"
    FILLER_ORDER = "filler-order"
    INSTANCE_ORDER = "instance-order"
    OPTION = "option"
