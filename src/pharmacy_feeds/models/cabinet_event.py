"""What the dispensing cabinet recorded."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from pharmacy_feeds.enums import CabinetAction


@dataclass(frozen=True)
class CabinetEvent:
    """What the dispensing cabinet recorded."""

    source_id: str
    patient_id: str
    staff_id: str
    unit: str
    ndc: str
    action: CabinetAction
    amount_mg: Decimal
    at: datetime
    witness_id: str | None

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.source_id
