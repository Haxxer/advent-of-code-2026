from __future__ import annotations

import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from aoc import YEAR
from aoc.days import ROOT, Day

# Puzzles unlock at midnight US Eastern (UTC-5 in December).
UNLOCK_TZ = timezone(timedelta(hours=-5))
SESSION_FILE = ROOT / ".session"
USER_AGENT = "github.com/Haxxer/advent-of-code-2026 (python urllib)"


def unlock_time(day: int) -> datetime:
    return datetime(YEAR, 12, day, tzinfo=UNLOCK_TZ)


def is_unlocked(day: int, now: datetime | None = None) -> bool:
    return (now or datetime.now(timezone.utc)) >= unlock_time(day)


def session_token() -> str | None:
    token = os.environ.get("AOC_SESSION")
    if token:
        return token.strip()
    if SESSION_FILE.is_file():
        return SESSION_FILE.read_text().strip() or None
    return None


def _warn(message: str) -> None:
    print(f"  ! {message}", file=sys.stderr)


def ensure_input(day: Day) -> Path | None:
    """Return the path to the day's input.txt, downloading it once if missing."""
    path = day.data_path("input")
    if path.is_file():
        return path
    if not is_unlocked(day.number):
        _warn(f"Day {day.number} unlocks at {unlock_time(day.number).isoformat()}")
        return None
    token = session_token()
    if token is None:
        _warn("No session token: set AOC_SESSION or create a .session file")
        return None

    url = f"https://adventofcode.com/{YEAR}/day/{day.number}/input"
    request = urllib.request.Request(
        url, headers={"Cookie": f"session={token}", "User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            body = response.read()
    except urllib.error.HTTPError as err:
        _warn(f"Fetching day {day.number} input failed: HTTP {err.code} (session token expired?)")
        return None
    except urllib.error.URLError as err:
        _warn(f"Fetching day {day.number} input failed: {err.reason}")
        return None

    path.write_bytes(body)
    print(f"  Downloaded {path.relative_to(ROOT)}", file=sys.stderr)
    return path
