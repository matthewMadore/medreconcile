"""The results of a load, as text."""

from collections import Counter

from pharmacy_feeds.repositories import LoadRepository
from pharmacy_feeds.rules.meanings import MEANINGS
from pharmacy_feeds.types import Connection


def make_report(conn: Connection) -> str:
    """Return the results of the newest load.

    People appear only as tokens.
    """
    loads = LoadRepository(conn)
    load_id = loads.find_latest()
    if load_id is None:
        return "Nothing has been loaded yet."
    lines = [f"LOAD {load_id}"]
    for status in loads.find_feed_status(load_id):
        lines.append(f"  {status.feed:<16}{status.rows:>6} rows{status.rejected:>4} rejected")
    flags, issues = loads.find_flags(load_id), loads.find_issues(load_id)
    lines += ["", f"DOES NOT ADD UP ({len(flags)})"]
    for flag in flags:
        meaning, often = MEANINGS[flag.rule]
        lines += [
            f"  {flag.rule}: {flag.detail}",
            f"    {meaning} Often explained by: {often}",
            f"    at {flag.at:%Y-%m-%d %H:%M}, staff {flag.staff_token},"
            f" patient {flag.patient_token}, drug {flag.ndc}",
        ]
    lines += ["", f"BAD DATA ({len(issues)})"]
    for kind, count in Counter(issue.kind for issue in issues).items():
        lines.append(f"  {kind:<26}{count:>4}")
    return "\n".join(lines)
