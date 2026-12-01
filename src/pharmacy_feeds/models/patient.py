"""A patient in the record system."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Patient:
    """A patient in the record system."""

    patient_id: str
    first_name: str
    last_name: str
    birth_date: date | None
    ssn: str | None

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.patient_id
