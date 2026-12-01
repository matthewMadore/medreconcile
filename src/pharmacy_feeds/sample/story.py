"""Problems planted in the sample, so that they can be found."""

from datetime import timedelta
from decimal import Decimal

from pharmacy_feeds.enums import CabinetAction
from pharmacy_feeds.sample.hospital import Hospital

PLANTED = 5
MINUTE, HOUR = timedelta(minutes=1), timedelta(hours=1)
DOSE = Decimal(5)


def plant_problems(hospital: Hospital) -> None:
    """Add one clear example of every problem."""
    start = hospital.start + 2 * HOUR
    people = [hospital.admit() for _ in range(PLANTED)]
    nurse, other = hospital.nurses[0], hospital.nurses[1]

    hospital.order(people[0], start)
    hospital.cabinet(people[0], nurse, CabinetAction.REMOVE, DOSE * 2, start)
    hospital.give(people[0], nurse, DOSE, start + 20 * MINUTE)

    hospital.order(people[1], start)
    hospital.give(people[1], other, DOSE, start + 20 * MINUTE)

    hospital.order(people[2], start)
    hospital.discharge(people[2], start + HOUR)
    hospital.cabinet(people[2], nurse, CabinetAction.REMOVE, DOSE, start + 3 * HOUR)
    hospital.give(people[2], nurse, DOSE, start + 3 * HOUR + MINUTE)

    hospital.cabinet(people[3], nurse, CabinetAction.REMOVE, DOSE, start)
    hospital.give(people[3], nurse, DOSE, start + MINUTE)

    hospital.order(people[4], start)
    hospital.cabinet(people[4], nurse, CabinetAction.REMOVE, DOSE, start)
    hospital.cabinet(people[4], nurse, CabinetAction.WASTE, DOSE, start + MINUTE)

    _plant_bad_data(hospital)


def _plant_bad_data(hospital: Hospital) -> None:
    """Record patients twice, with mistakes, and break some rows."""
    hospital.copy_patient(0, last_name="+e")
    hospital.copy_patient(1, ssn="one digit")
    hospital.copy_patient(2, names="swapped")
    hospital.copy_patient(3, ssn="000-12-3456")
    hospital.copy_patient(4, birth_date="1850-01-01", first_name="Zed", last_name="Zimmer")
    hospital.add_bad_rows()
