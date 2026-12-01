"""What the chart says about a dose."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from pharmacy_feeds.enums import AdministrationStatus

# In each of these, at least some of the dose reached the patient.
GIVEN = {
    AdministrationStatus.IN_PROGRESS,
    AdministrationStatus.ON_HOLD,
    AdministrationStatus.COMPLETED,
    AdministrationStatus.STOPPED,
}


@dataclass(frozen=True)
class Administration:
    """What the chart says about a dose."""

    source_id: str
    patient_id: str
    staff_id: str
    ndc: str
    amount_mg: Decimal | None
    at: datetime
    status: AdministrationStatus

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.source_id

    @property
    def is_given(self) -> bool:
        """Return whether the dose counts as given."""
        return self.status in GIVEN
