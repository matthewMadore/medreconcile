"""The feeds, by the name of their table."""

from enum import StrEnum


class FeedName(StrEnum):
    """The feeds, by the name of their table."""

    DRUGS = "drugs"
    STAFF = "staff"
    PATIENTS = "patients"
    ENCOUNTERS = "encounters"
    ORDERS = "orders"
    ADMINISTRATIONS = "administrations"
    CABINET_EVENTS = "cabinet_events"
