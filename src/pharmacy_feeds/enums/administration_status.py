"""What became of a dose, in the words of FHIR."""

from enum import StrEnum


class AdministrationStatus(StrEnum):
    """What became of a dose, in the words of FHIR."""

    IN_PROGRESS = "in-progress"
    NOT_DONE = "not-done"
    ON_HOLD = "on-hold"
    COMPLETED = "completed"
    ENTERED_IN_ERROR = "entered-in-error"
    STOPPED = "stopped"
    UNKNOWN = "unknown"
