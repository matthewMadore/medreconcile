"""Command-line interface."""

import argparse
import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from pharmacy_feeds.anonymize.anonymize_folder import anonymize_folder
from pharmacy_feeds.anonymize.anonymizer import Anonymizer
from pharmacy_feeds.anonymize.keyed_hash import KeyedHash
from pharmacy_feeds.database import connect, run_migrations
from pharmacy_feeds.logging_config import configure_logging
from pharmacy_feeds.pipeline.run import run_pipeline
from pharmacy_feeds.report import make_report
from pharmacy_feeds.sample.write_sample import write_sample

logger = logging.getLogger(__name__)


def sample(args: argparse.Namespace) -> None:
    """Write invented feeds."""
    write_sample(args.folder)


def load(args: argparse.Namespace) -> None:
    """Load the feeds and find what does not add up."""
    with connect() as conn:
        run_migrations(conn)
        run_pipeline(conn, args.folder, _make_hash(), datetime.now(UTC).date())


def report(args: argparse.Namespace) -> None:
    """Print the results of the newest load."""
    with connect() as conn:
        run_migrations(conn)
        print(make_report(conn))


def anonymize(args: argparse.Namespace) -> None:
    """Write a copy of every feed without personal values."""
    anonymize_folder(args.folder, args.target, Anonymizer(_make_hash()))


def make_parser() -> argparse.ArgumentParser:
    """Describe the commands."""
    parser = argparse.ArgumentParser(prog="pharmacy-feeds")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in (sample, load, report, anonymize):
        added = commands.add_parser(command.__name__, help=command.__doc__)
        added.set_defaults(run=command)
        if command is not report:
            added.add_argument("--folder", type=Path, default=Path("data/feeds"))
        if command is anonymize:
            added.add_argument("--target", type=Path, default=Path("data/safe"))
    return parser


def main() -> int:
    """Run one command and return the exit code."""
    args = make_parser().parse_args()
    configure_logging()
    try:
        args.run(args)
    except Exception as error:
        # Error text can hold values, so only its kind is logged.
        logger.error("%s failed kind=%s", args.command, type(error).__name__)
        return 1
    logger.info("%s finished", args.command)
    return 0


def _make_hash() -> KeyedHash:
    """Return the keyed hash, using the secret key."""
    return KeyedHash(os.environ.get("ANONYMIZE_KEY", ""))


if __name__ == "__main__":
    sys.exit(main())
