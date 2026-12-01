"""What became of an order, in the words of FHIR."""

from enum import StrEnum


class OrderStatus(StrEnum):
    """What became of an order, in the words of FHIR."""

    ACTIVE = "active"
    ON_HOLD = "on-hold"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    ENTERED_IN_ERROR = "entered-in-error"
    STOPPED = "stopped"
    DRAFT = "draft"
    UNKNOWN = "unknown"
