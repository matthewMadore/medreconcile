"""Rules that find records to review."""

from enum import StrEnum


class Rule(StrEnum):
    """Rules that find records to review."""

    UNACCOUNTED = "unaccounted"
    GIVEN_NOT_TAKEN = "given_not_taken"
    AFTER_DISCHARGE = "after_discharge"
    NO_ORDER = "no_order"
    WASTE_NOT_WITNESSED = "waste_not_witnessed"
