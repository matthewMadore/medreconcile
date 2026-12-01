"""Proof that no personal value survived."""

from pharmacy_feeds.anonymize.leak_error import LeakError
from pharmacy_feeds.enums import PiiKind
from pharmacy_feeds.fhir.references import split_reference

KEPT = {PiiKind.NONE, PiiKind.ZIP_CODE}
SEARCHED = {
    PiiKind.IDENTIFIER,
    PiiKind.REFERENCE,
    PiiKind.SSN,
    PiiKind.EMAIL,
    PiiKind.PHONE,
}


def check_for_leaks(
    original: dict[str, str], replaced: dict[str, str], kinds: dict[str, PiiKind]
) -> None:
    """Raise if a personal value is unchanged or an ID is repeated.

    The message names the field and never the value.
    """
    text = "\n".join(replaced.values())
    for name, kind in kinds.items():
        value = original[name]
        if kind in KEPT or not value.strip():
            continue
        if replaced[name] == value:
            raise LeakError(f"{name} was not replaced")
        secret = split_reference(value)[1] if kind is PiiKind.REFERENCE else value.strip()
        if kind in SEARCHED and secret in text:
            raise LeakError(f"{name} appears in the output")
