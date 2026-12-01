"""What a field reveals, which decides its replacement."""

from enum import StrEnum


class PiiKind(StrEnum):
    """What a field reveals, which decides its replacement."""

    NONE = "none"
    IDENTIFIER = "identifier"
    REFERENCE = "reference"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    SSN = "ssn"
    EMAIL = "email"
    PHONE = "phone"
    ZIP_CODE = "zip_code"
    BIRTH_DATE = "birth_date"
    MOMENT = "moment"
    FREE_TEXT = "free_text"
