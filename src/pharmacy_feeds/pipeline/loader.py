"""Loading of every feed into the database, as tokens."""

from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any

from psycopg import sql

from pharmacy_feeds.enums import FeedName, IssueKind
from pharmacy_feeds.feeds import FEEDS, Feed
from pharmacy_feeds.models import (
    Administration,
    CabinetEvent,
    Drug,
    Encounter,
    Order,
    Patient,
    Reject,
    StaffMember,
)
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from pharmacy_feeds.quality.ssn import is_valid_ssn
from pharmacy_feeds.types import Connection

OLDEST_AGE = 120
SAME, DIFFERENT = "arrived again", "arrived again with other values"
CLOCKED = {FeedName.ADMINISTRATIONS, FeedName.CABINET_EVENTS}
ADD_ISSUE = """
    insert into issues (load_id, kind, feed, record_token, detail) values (%s, %s, %s, %s, %s)
"""


class Loader:
    """Reads feeds and writes rows without personal values."""

    def __init__(self, conn: Connection, tokenizer: Tokenizer, today: date) -> None:
        """Set the connection, the tokens and the date for ages."""
        self._conn = conn
        self._tokens = tokenizer
        self._today = today

    def load(self, folder: Path, load_id: int) -> None:
        """Load every feed."""
        for feed in FEEDS:
            self._load_feed(feed, folder, load_id)
            self._conn.execute(sql.SQL("analyze {}").format(sql.Identifier(feed.name)))
        self._conn.execute(
            """update loads set newest_at = (select min(newest_at) from feed_status
                   where load_id = %(load)s and newest_at is not null)
               where id = %(load)s""",
            {"load": load_id},
        )

    def _load_feed(self, feed: Feed[Any], folder: Path, load_id: int) -> None:
        """Load one feed, keeping the first of any repeated record."""
        kept: dict[str, Any] = {}
        rejects: list[Reject] = []
        repeats: list[tuple[str, str]] = []
        for record in feed.read(folder):
            if isinstance(record, Reject):
                rejects.append(record)
            elif record.key not in kept:
                kept[record.key] = record
            else:
                detail = SAME if record == kept[record.key] else DIFFERENT
                repeats.append((self._tokens.record(feed.name, record.key), detail))
        records = list(kept.values())
        rows = [(load_id, *values) for record in records for values in self._to_rows(record)]
        table = sql.SQL("copy {} from stdin").format(sql.Identifier(feed.name))
        with self._conn.cursor() as cur:
            with cur.copy(table) as copy:
                for row in rows:
                    copy.write_row(row)
            cur.executemany(
                ADD_ISSUE,
                [
                    (load_id, IssueKind.REJECTED_ROW, feed.name, f"line {item.line}", item.reason)
                    for item in rejects
                ]
                + [
                    (load_id, IssueKind.REPEATED_RECORD, feed.name, token, detail)
                    for token, detail in repeats
                ],
            )
        moments = [record.at for record in records if feed.name in CLOCKED]
        newest = max(moments, default=None)
        self._conn.execute(
            "insert into feed_status values (%s, %s, %s, %s, %s)",
            (load_id, feed.name, len(records), len(rejects), newest),
        )

    def _to_rows(self, record: object) -> Iterator[tuple[object, ...]]:
        """Return a record as the row of its table."""
        tokens = self._tokens
        match record:
            case Drug():
                yield record.ndc, record.name, record.is_controlled
            case StaffMember():
                yield (tokens.staff(record.staff_id),)
            case Patient():
                yield self._patient_row(record)
            case Encounter():
                yield (
                    tokens.record(FeedName.ENCOUNTERS, record.source_id),
                    tokens.patient(record.patient_id),
                    record.unit,
                    record.admitted_at,
                    record.discharged_at,
                )
            case Order():
                yield (
                    tokens.record(FeedName.ORDERS, record.source_id),
                    tokens.patient(record.patient_id),
                    record.ndc,
                    record.dose_mg,
                    record.starts_at,
                    record.ends_at,
                    record.status,
                    record.intent,
                    record.is_in_force,
                )
            case Administration():
                yield (
                    tokens.record(FeedName.ADMINISTRATIONS, record.source_id),
                    tokens.patient(record.patient_id),
                    tokens.staff(record.staff_id),
                    record.ndc,
                    record.amount_mg,
                    record.at,
                    record.status,
                    record.is_given,
                )
            case CabinetEvent():
                yield (
                    tokens.record(FeedName.CABINET_EVENTS, record.source_id),
                    tokens.patient(record.patient_id),
                    tokens.staff(record.staff_id),
                    record.unit,
                    record.ndc,
                    record.action,
                    record.amount_mg,
                    record.at,
                    tokens.staff(record.witness_id) if record.witness_id else None,
                )

    def _patient_row(self, patient: Patient) -> tuple[object, ...]:
        """Return what is kept about a patient."""
        return (
            self._tokens.patient(patient.patient_id),
            self._tokens.ssn(patient.ssn) if patient.ssn else None,
            self._tokens.person(patient),
            self._tokens.swapped_person(patient),
            is_possible_birth_date(patient.birth_date, self._today),
            is_valid_ssn(patient.ssn) if patient.ssn else None,
        )


def is_possible_birth_date(birth_date: date | None, today: date) -> bool:
    """Return whether someone with this birth date could be alive."""
    return (
        birth_date is not None
        and today.year - OLDEST_AGE <= birth_date.year
        and (birth_date <= today)
    )
