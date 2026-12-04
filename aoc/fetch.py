from __future__ import annotations

import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from aoc import YEAR
from aoc.days import ROOT, Day
from aoc.puzzle import puzzle_complete, puzzle_to_markdown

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


def _download(day: int, path: str, what: str) -> bytes | None:
    """GET adventofcode.com/<YEAR>/day/<day><path> with the session cookie."""
    if not is_unlocked(day):
        _warn(f"Day {day} unlocks at {unlock_time(day).isoformat()}")
        return None
    token = session_token()
    if token is None:
        _warn("No session token: set AOC_SESSION or create a .session file")
        return None

    url = f"https://adventofcode.com/{YEAR}/day/{day}{path}"
    request = urllib.request.Request(
        url, headers={"Cookie": f"session={token}", "User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.read()
    except urllib.error.HTTPError as err:
        _warn(f"Fetching day {day} {what} failed: HTTP {err.code} (session token expired?)")
    except urllib.error.URLError as err:
        _warn(f"Fetching day {day} {what} failed: {err.reason}")
    return None


def _report(path: Path) -> None:
    shown = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    print(f"  Downloaded {shown}", file=sys.stderr)


def ensure_input(day: Day) -> Path | None:
    """Return the path to the day's input.txt, downloading it once if missing."""
    path = day.data_path("input")
    if path.is_file():
        return path
    body = _download(day.number, "/input", "input")
    if body is None:
        return None
    path.write_bytes(body)
    _report(path)
    return path


def ensure_puzzle(day: Day) -> Path | None:
    """Return the path to the day's puzzle.md, downloading it until it has both parts."""
    path = day.path / "puzzle.md"
    if path.is_file() and puzzle_complete(path.read_text()):
        return path
    body = _download(day.number, "", "puzzle text")
    if body is None:
        return path if path.is_file() else None
    markdown = puzzle_to_markdown(body.decode("utf-8"))
    if not markdown:
        _warn(f"No puzzle text found on the day {day.number} page")
        return path if path.is_file() else None
    path.write_text(markdown)
    _report(path)
    return path
