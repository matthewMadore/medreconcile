"""Every feed, in the order they are loaded."""

from typing import Any

from pharmacy_feeds.feeds.administrations_feed import AdministrationsFeed
from pharmacy_feeds.feeds.cabinet_feed import CabinetFeed
from pharmacy_feeds.feeds.drugs_feed import DrugsFeed
from pharmacy_feeds.feeds.encounters_feed import EncountersFeed
from pharmacy_feeds.feeds.feed import Feed
from pharmacy_feeds.feeds.orders_feed import OrdersFeed
from pharmacy_feeds.feeds.patients_feed import PatientsFeed
from pharmacy_feeds.feeds.staff_feed import StaffFeed

FEEDS: tuple[Feed[Any], ...] = (
    DrugsFeed(),
    StaffFeed(),
    PatientsFeed(),
    EncountersFeed(),
    OrdersFeed(),
    AdministrationsFeed(),
    CabinetFeed(),
)
