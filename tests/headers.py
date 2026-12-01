"""Column names of the CSV feeds, written out on purpose."""

HEADERS = {
    "drugs": ["ndc", "name", "is_controlled"],
    "staff": ["staff_id", "first_name", "last_name"],
    "encounters": ["encounter_id", "patient_id", "unit", "admitted_at", "discharged_at"],
    "cabinet_events": [
        "event_id",
        "patient_id",
        "staff_id",
        "unit",
        "ndc",
        "action",
        "amount_mg",
        "at",
        "witness_id",
    ],
}
