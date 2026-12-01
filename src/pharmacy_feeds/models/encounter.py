"""A patient's stay."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Encounter:
    """A patient's stay."""

    source_id: str
    patient_id: str
    unit: str
    admitted_at: datetime
    discharged_at: datetime | None

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.source_id
