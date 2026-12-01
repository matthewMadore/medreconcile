"""A drug in the reference list."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Drug:
    """A drug in the reference list."""

    ndc: str
    name: str
    is_controlled: bool

    @property
    def key(self) -> str:
        """Return what identifies the record in its feed."""
        return self.ndc
