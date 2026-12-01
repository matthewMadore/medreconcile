"""Records that do not add up."""

from dataclasses import dataclass
from datetime import datetime

from pharmacy_feeds.enums import Rule


@dataclass(frozen=True)
class Flag:
    """Records that do not add up."""

    key: str
    rule: Rule
    staff_token: str | None
    patient_token: str | None
    unit: str | None
    ndc: str | None
    at: datetime | None
    detail: str
