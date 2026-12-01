"""An invented hospital, for one day."""

import csv
import json
import random
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from pharmacy_feeds.enums import AdministrationStatus, CabinetAction, OrderIntent, OrderStatus
from pharmacy_feeds.fhir.systems import EMAIL, NDC, UCUM, US_SSN

OPIOID, OTHER_OPIOID, PLAIN = "00000-0001-01", "00000-0002-01", "00000-0003-01"
DRUGS = (
    (OPIOID, "Oxycodone 5 mg", "yes"),
    (OTHER_OPIOID, "Morphine 10 mg", "yes"),
    (PLAIN, "Acetaminophen 325 mg", "no"),
)
FIRST = "Ana Ben Cara Dev Eli Fay Gus Hana Ivan June".split()
LAST = "Abbot Brook Cole Dunn Ellis Frost Grant Hale Irwin Judd".split()
UNIT, NURSES, ROUTINE = "4 West", 10, 40
DAY_HOURS = 24
COPIES_FROM = 900_000_000
MINUTE, HOUR = timedelta(minutes=1), timedelta(hours=1)

type Row = dict[str, Any]


class Hospital:
    """Collects the rows of every feed."""

    def __init__(self, start: datetime, seed: int = 7) -> None:
        """Set the first moment and hire the nurses."""
        self.start = start
        self.nurses = [f"S{number:010}" for number in range(1, NURSES + 1)]
        self._rng = random.Random(seed)
        self._patients: list[Row] = []
        self._encounters: dict[str, Row] = {}
        self._orders: list[Row] = []
        self._administrations: list[Row] = []
        self._cabinet: list[Row] = []
        self._bad_lines: list[str] = []

    def admit(self) -> str:
        """Add a patient and return the ID."""
        number = len(self._patients) + 1
        patient = f"P{number:010}"
        self._patients.append(self._make_patient(patient, number))
        self._encounters[patient] = {
            "encounter_id": f"E{number:010}",
            "patient_id": patient,
            "unit": UNIT,
            "admitted_at": self._text(self.start - 12 * HOUR),
            "discharged_at": "",
        }
        return patient

    def discharge(self, patient: str, at: datetime) -> None:
        """End a patient's stay."""
        self._encounters[patient]["discharged_at"] = self._text(at)

    def order(self, patient: str, at: datetime, dose: Decimal = Decimal(5)) -> None:
        """Order a dose every four hours."""
        self._orders.append(
            {
                "resourceType": "MedicationRequest",
                "id": f"O{len(self._orders) + 1:010}",
                "status": OrderStatus.ACTIVE.value,
                "intent": OrderIntent.ORDER.value,
                "medicationCodeableConcept": _make_drug(OPIOID),
                "subject": {"reference": f"Patient/{patient}"},
                "authoredOn": self._text(at - HOUR),
                "dosageInstruction": [
                    {
                        "timing": {
                            "repeat": {
                                "boundsPeriod": {
                                    "start": self._text(at - HOUR),
                                    "end": self._text(at + 24 * HOUR),
                                },
                                "frequency": 1,
                                "period": 4,
                                "periodUnit": "h",
                            }
                        },
                        "asNeededBoolean": True,
                        "doseAndRate": [{"doseQuantity": _make_quantity(dose)}],
                    }
                ],
            }
        )

    def cabinet(
        self,
        patient: str,
        nurse: str,
        action: CabinetAction,
        amount: Decimal,
        at: datetime,
        witness: str = "",
    ) -> None:
        """Record an event at the cabinet."""
        self._cabinet.append(
            {
                "event_id": f"C{len(self._cabinet) + 1:010}",
                "patient_id": patient,
                "staff_id": nurse,
                "unit": UNIT,
                "ndc": OPIOID,
                "action": action.value,
                "amount_mg": str(amount),
                "at": self._text(at),
                "witness_id": witness,
            }
        )

    def give(self, patient: str, nurse: str, amount: Decimal, at: datetime) -> None:
        """Record a dose in the chart."""
        self._administrations.append(
            {
                "resourceType": "MedicationAdministration",
                "id": f"A{len(self._administrations) + 1:010}",
                "status": AdministrationStatus.COMPLETED.value,
                "medicationCodeableConcept": _make_drug(OPIOID),
                "subject": {"reference": f"Patient/{patient}"},
                "effectiveDateTime": self._text(at),
                "performer": [{"actor": {"reference": f"Practitioner/{nurse}"}}],
                "dosage": {"dose": _make_quantity(amount)},
            }
        )

    def run_routine(self) -> None:
        """Add a normal day, in which everything adds up."""
        for number in range(ROUTINE):
            patient, nurse = self.admit(), self.nurses[number % NURSES]
            moment = self.start + HOUR + self._rng.randrange(600) * MINUTE
            self.order(patient, moment)
            self.cabinet(patient, nurse, CabinetAction.REMOVE, Decimal(5), moment)
            if number % 8 == 0:
                witness = self.nurses[(number + 1 + number // 8 % (NURSES - 1)) % NURSES]
                self.cabinet(
                    patient, nurse, CabinetAction.WASTE, Decimal(2), moment + 5 * MINUTE, witness
                )
                self.give(patient, nurse, Decimal(3), moment + 10 * MINUTE)
            else:
                self.give(patient, nurse, Decimal(5), moment + 10 * MINUTE)

    def close_day(self) -> None:
        """End the day for both feeds with a normal dose."""
        patient, moment = self.admit(), self.start + (DAY_HOURS - 1) * HOUR
        night_nurse = self.nurses[-1]
        self.order(patient, moment)
        self.cabinet(patient, night_nurse, CabinetAction.REMOVE, Decimal(5), moment)
        self.give(patient, night_nurse, Decimal(5), moment + MINUTE)

    def copy_patient(self, index: int, **changes: str) -> None:
        """Record a patient a second time, with mistakes."""
        copy = json.loads(json.dumps(self._patients[index]))
        copy["id"] = f"P{COPIES_FROM + index:010}"
        name, ssn = copy["name"][0], copy["identifier"][0]
        if changes.get("names") == "swapped":
            name["family"], name["given"] = name["given"][0], [name["family"]]
        if "first_name" in changes:
            name["given"] = [changes["first_name"]]
        if "last_name" in changes:
            added = changes["last_name"]
            name["family"] = name["family"] + added[1:] if added[0] == "+" else added
        if changes.get("ssn") == "one digit":
            last = ssn["value"][-1]
            ssn["value"] = ssn["value"][:-1] + str((int(last) + 1) % 10)
        elif "ssn" in changes:
            ssn["value"] = changes["ssn"]
        copy["birthDate"] = changes.get("birth_date", copy["birthDate"])
        self._patients.append(copy)

    def add_bad_rows(self) -> None:
        """Add rows that are unknown, impossible or unreadable."""
        patient = self._patients[0]["id"]
        self._encounters["bad"] = {
            "encounter_id": "E9999999999",
            "patient_id": patient,
            "unit": UNIT,
            "admitted_at": self._text(self.start),
            "discharged_at": self._text(self.start - HOUR),
        }
        for changes in (
            {"ndc": "99999-9999-99"},
            {"patient_id": "P9999999999", "ndc": PLAIN},
            {"staff_id": "S9999999999", "ndc": PLAIN},
            {"amount_mg": "0", "ndc": PLAIN},
            {"amount_mg": "five"},
        ):
            self.cabinet(
                patient, self.nurses[0], CabinetAction.RETURN, Decimal(5), self.start + HOUR
            )
            self._cabinet[-1].update(changes)
        repeated = dict(self._cabinet[0])
        self._cabinet.append(repeated)
        self._bad_lines.append("this is not JSON")

    def write(self, folder: Path) -> None:
        """Write every feed."""
        folder.mkdir(parents=True, exist_ok=True)
        drugs = [dict(zip(("ndc", "name", "is_controlled"), drug, strict=True)) for drug in DRUGS]
        _write_csv(folder / "drugs.csv", drugs)
        _write_csv(folder / "staff.csv", [self._make_staff(nurse) for nurse in self.nurses])
        _write_csv(folder / "encounters.csv", list(self._encounters.values()))
        _write_csv(folder / "cabinet.csv", self._cabinet)
        _write_json(folder / "patients.ndjson", self._patients)
        _write_json(folder / "orders.ndjson", self._orders)
        _write_json(folder / "administrations.ndjson", self._administrations)
        with (folder / "administrations.ndjson").open("a") as output:
            output.writelines(f"{line}\n" for line in self._bad_lines)

    def _make_patient(self, patient: str, number: int) -> Row:
        """Return a FHIR patient."""
        first, last = FIRST[number % 10], LAST[(number // 10) % 10]
        ssn = f"{100 + number * 7 % 500}-{10 + number * 13 % 89}-{1000 + number * 391 % 8999}"
        born = datetime(1940, 1, 1) + timedelta(days=number * 137 % 16000)
        email = f"{first}.{last}{number * 7919 % 9999}@gmail.com".lower()
        return {
            "resourceType": "Patient",
            "id": patient,
            "identifier": [{"system": US_SSN, "value": ssn}],
            "name": [{"use": "official", "family": last, "given": [first]}],
            "birthDate": f"{born:%Y-%m-%d}",
            "telecom": [
                {"system": EMAIL, "value": email},
                {"system": "phone", "value": f"503-555-{1000 + number}"},
            ],
            "address": [
                {
                    "text": f"{number} Mill Street, home of {first}",
                    "postalCode": f"{97001 + number}",
                }
            ],
        }

    def _make_staff(self, nurse: str) -> Row:
        """Return a staff member."""
        number = int(nurse[1:])
        return {
            "staff_id": nurse,
            "first_name": FIRST[-number % 10],
            "last_name": f"{LAST[number % 10]}ton",
        }

    def _text(self, moment: datetime) -> str:
        """Return a moment with its offset."""
        return moment.isoformat()


def _make_drug(ndc: str) -> Row:
    """Return a drug as a FHIR CodeableConcept."""
    names = {code: name for code, name, _ in DRUGS}
    return {"coding": [{"system": NDC, "code": ndc, "display": names[ndc]}]}


def _make_quantity(amount: Decimal) -> Row:
    """Return milligrams as a FHIR Quantity."""
    value = int(amount) if amount == int(amount) else float(amount)
    return {"value": value, "unit": "mg", "system": UCUM, "code": "mg"}


def _write_csv(path: Path, rows: list[Row]) -> None:
    """Write rows with a header."""
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _write_json(path: Path, rows: list[Row]) -> None:
    """Write one record per line."""
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
