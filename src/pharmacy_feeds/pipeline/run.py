"""One run, from the feeds to the results."""

import logging
from datetime import date
from pathlib import Path

from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.pipeline.loader import Loader
from pharmacy_feeds.pipeline.tokenizer import Tokenizer
from pharmacy_feeds.quality.apply_checks import apply_checks
from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.rules.apply_rules import apply_rules
from pharmacy_feeds.types import Connection

logger = logging.getLogger(__name__)


def run_pipeline(conn: Connection, folder: Path, keyed_hash: KeyedHash, today: date) -> int:
    """Load and check the feeds, all together or not at all."""
    with conn.transaction():
        loads = LoadRepository(conn)
        load_id = loads.start()
        Loader(conn, Tokenizer(keyed_hash), today).load(folder, load_id)
        flags = apply_rules(conn, load_id)
        apply_checks(conn, load_id)
        issues = len(loads.find_issues(load_id))
        loads.finish(load_id)
    logger.info("load=%d flags=%d issues=%d", load_id, flags, issues)
    return load_id
