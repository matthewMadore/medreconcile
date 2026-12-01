"""Tokens that stand for personal values in the database."""

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.models import Patient
from pharmacy_feeds.pipeline.normalize import normalize_digits, normalize_text

LENGTH = 16


class Tokenizer:
    """Turns IDs and combined keys into tokens."""

    def __init__(self, keyed_hash: KeyedHash) -> None:
        """Set the keyed hash."""
        self._hash = keyed_hash

    def patient(self, patient_id: str) -> str:
        """Return the token of a patient."""
        return f"P{self._hash.token('patient', patient_id, LENGTH)}"

    def staff(self, staff_id: str) -> str:
        """Return the token of a staff member."""
        return f"S{self._hash.token('staff', staff_id, LENGTH)}"

    def record(self, feed: str, source_id: str) -> str:
        """Return the token of one record of a feed."""
        return f"R{self._hash.token(f'record:{feed}', source_id, LENGTH)}"

    def ssn(self, ssn: str) -> str:
        """Return the token of a number, however it is written."""
        return self._hash.token("ssn", normalize_digits(ssn), LENGTH)

    def person(self, patient: Patient) -> str:
        """Return the token of both names and the birth date."""
        return self._combine(patient.first_name, patient.last_name, patient)

    def swapped_person(self, patient: Patient) -> str:
        """Return the same with the names the other way around."""
        return self._combine(patient.last_name, patient.first_name, patient)

    def _combine(self, first: str, last: str, patient: Patient) -> str:
        """Return the token of a combined key."""
        parts = (normalize_text(first), normalize_text(last), str(patient.birth_date))
        return self._hash.token("person", "|".join(parts), LENGTH)
