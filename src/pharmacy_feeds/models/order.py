"""What a prescriber asked for."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from pharmacy_feeds.enums import OrderIntent, OrderStatus

# A stopped order allowed the doses before it was stopped.
IN_FORCE = {OrderStatus.ACTIVE, OrderStatus.ON_HOLD, OrderStatus.COMPLETED, OrderStatus.STOPPED}
NOT_FIRM = {OrderIntent.PROPOSAL, OrderIntent.PLAN, OrderIntent.OPTION}


@dataclass(frozen=True)
class Order:
    """What a prescriber asked for."""

    source_id: str
    patient_id: str
    ndc: str
    dose_mg: Decimal
    starts_at: datetime
    ends_at: datetime | None
    status: OrderStatus
    intent: OrderIntent
    is_prohibition: bool

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.source_id

    @property
    def is_in_force(self) -> bool:
        """Return whether the order allows a dose to be given."""
        return self.status in IN_FORCE and self.intent not in NOT_FIRM and not self.is_prohibition
