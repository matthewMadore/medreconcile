"""Kinds of bad data."""

from enum import StrEnum


class IssueKind(StrEnum):
    """Kinds of bad data."""

    REJECTED_ROW = "rejected_row"
    REPEATED_RECORD = "repeated_record"
    INVALID_SSN = "invalid_ssn"
    SHARED_SSN = "shared_ssn"
    SAME_NAME_AND_BIRTH_DATE = "same_name_and_birth_date"
    SWAPPED_NAMES = "swapped_names"
    IMPOSSIBLE_BIRTH_DATE = "impossible_birth_date"
    IMPOSSIBLE_STAY = "impossible_stay"
    UNKNOWN_DRUG = "unknown_drug"
    UNKNOWN_PATIENT = "unknown_patient"
    UNKNOWN_STAFF = "unknown_staff"
    NOT_POSITIVE = "not_positive"
