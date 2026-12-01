"""Tests that pin values stored in the database."""

from pharmacy_feeds import enums

EXPECTED = {
    "AdministrationStatus": [
        "in-progress",
        "not-done",
        "on-hold",
        "completed",
        "entered-in-error",
        "stopped",
        "unknown",
    ],
    "CabinetAction": ["remove", "return", "waste", "cancel"],
    "FeedName": [
        "drugs",
        "staff",
        "patients",
        "encounters",
        "orders",
        "administrations",
        "cabinet_events",
    ],
    "IssueKind": [
        "rejected_row",
        "repeated_record",
        "invalid_ssn",
        "shared_ssn",
        "same_name_and_birth_date",
        "swapped_names",
        "impossible_birth_date",
        "impossible_stay",
        "unknown_drug",
        "unknown_patient",
        "unknown_staff",
        "not_positive",
    ],
    "OrderIntent": [
        "proposal",
        "plan",
        "order",
        "original-order",
        "reflex-order",
        "filler-order",
        "instance-order",
        "option",
    ],
    "OrderStatus": [
        "active",
        "on-hold",
        "cancelled",
        "completed",
        "entered-in-error",
        "stopped",
        "draft",
        "unknown",
    ],
    "PiiKind": [
        "none",
        "identifier",
        "reference",
        "first_name",
        "last_name",
        "ssn",
        "email",
        "phone",
        "zip_code",
        "birth_date",
        "moment",
        "free_text",
    ],
    "Rule": [
        "unaccounted",
        "given_not_taken",
        "after_discharge",
        "no_order",
        "waste_not_witnessed",
    ],
}


def test_values() -> None:
    found = {name: [item.value for item in getattr(enums, name)] for name in enums.__all__}

    assert found == EXPECTED
