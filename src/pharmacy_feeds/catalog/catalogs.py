"""The catalog of every feed."""

from pharmacy_feeds.catalog.administrations import ADMINISTRATION_PATHS
from pharmacy_feeds.catalog.cabinet_events import CABINET_FIELDS
from pharmacy_feeds.catalog.drugs import DRUG_FIELDS
from pharmacy_feeds.catalog.encounters import ENCOUNTER_FIELDS
from pharmacy_feeds.catalog.orders import ORDER_PATHS
from pharmacy_feeds.catalog.patients import PATIENT_PATHS
from pharmacy_feeds.catalog.staff import STAFF_FIELDS
from pharmacy_feeds.enums import FeedName

CATALOGS = {
    FeedName.DRUGS: DRUG_FIELDS,
    FeedName.STAFF: STAFF_FIELDS,
    FeedName.PATIENTS: PATIENT_PATHS,
    FeedName.ENCOUNTERS: ENCOUNTER_FIELDS,
    FeedName.ORDERS: ORDER_PATHS,
    FeedName.ADMINISTRATIONS: ADMINISTRATION_PATHS,
    FeedName.CABINET_EVENTS: CABINET_FIELDS,
}
