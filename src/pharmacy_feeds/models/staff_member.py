"""Someone who handles drugs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StaffMember:
    """Someone who handles drugs."""

    staff_id: str
    first_name: str
    last_name: str

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.staff_id
