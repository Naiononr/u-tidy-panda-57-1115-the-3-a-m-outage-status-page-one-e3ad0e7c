#!/usr/bin/env python3
"""Pick the best 3 A.M. outage status-page one-liner.

A good status line at 3 A.M. does three jobs in one breath: admits
the outage plainly, says humans are on it, and talks the reader out
of hammering refresh. Candidates are scored on those three beats
and must fit a tight 140-character cap.
"""

import os
from pathlib import Path

CAP = 140

CANDIDATES = [
    "3 A.M. status: we're down, we're on it, and nobody needs to refresh — the next update lands before your coffee does.",
    "We are aware of the outage and our engineers are investigating; updates will follow as more information becomes available.",
    "Something broke at 3 A.M., the on-call engineer is awake and annoyed on your behalf, and a fix is already in progress.",
    "Status: down. Cause: unknown. Coffee: brewing. Next update in fifteen minutes, sooner if the servers confess.",
    "The site is having a small lie-down; please hold your refreshes while we talk it back onto its feet.",
]

MARKERS = ("3 A.M.", "down", "on it", "refresh", "update", "coffee")


def score(line: str) -> tuple:
    """Reject over-cap lines; reward covering all three beats."""
    if len(line) > CAP:
        return (-1, 0, 0)
    hits = sum(1 for marker in MARKERS if marker in line)
    # Corporate filler ("aware", "investigating") is what readers
    # distrust at 3 A.M., so it actively costs points.
    filler = sum(1 for word in ("aware", "investigating", "available") if word in line)
    # A concrete promise ("before your coffee") beats a vague ETA,
    # so lines that name a human-scale deadline get the tie-break.
    concrete = "coffee" in line or "minutes" in line
    return (hits - filler, int(concrete), len(line))


def pick_best(lines):
    return max(lines, key=score)


def output_path() -> Path:
    env = os.environ.get("OUTPUT_DIR")
    if env:
        return Path(env) / "entry.txt"
    if Path("/output").is_dir():
        return Path("/output/entry.txt")
    return Path("output/entry.txt")


def main() -> None:
    winner = pick_best(CANDIDATES)
    assert len(winner) <= CAP, f"winner is {len(winner)} chars, cap is {CAP}"
    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(winner, encoding="utf-8")
    read_back = target.read_text(encoding="utf-8")
    assert read_back == winner, "read-back does not match the winning line"
    assert not read_back.endswith("\n"), "entry must not end with a newline"
    print(f"wrote {len(winner)} chars to {target}")
    print(winner)


if __name__ == "__main__":
    main()
