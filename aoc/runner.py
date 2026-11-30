from __future__ import annotations

import time
import traceback
from dataclasses import dataclass
from enum import Enum

from aoc.days import PARTS, Day
from aoc.fetch import ensure_input


class Status(Enum):
    CORRECT = "✓"
    WRONG = "✗"
    UNCHECKED = "?"
    ERROR = "!"
    MISSING = "-"


@dataclass
class PartResult:
    part: str
    status: Status
    answer: str | None = None
    expected: str | None = None
    seconds: float = 0.0
    error: str | None = None


def run_day(day: Day, name: str = "input", fetch: bool = True) -> list[PartResult] | None:
    """Run every part of a day against <name>.txt. Returns None when the data file is unavailable."""
    path = ensure_input(day) if name == "input" and fetch else day.data_path(name)
    if path is None or not path.is_file():
        return None
    data = path.read_text()

    try:
        module = day.load()
    except Exception:
        return [PartResult(part, Status.ERROR, error=traceback.format_exc()) for part in PARTS]

    expected = day.expected().get(name, {})
    results = []
    for part in PARTS:
        fn = getattr(module, part, None)
        if fn is None:
            results.append(PartResult(part, Status.MISSING))
            continue
        start = time.perf_counter()
        try:
            raw = fn(data)
        except Exception:
            results.append(
                PartResult(part, Status.ERROR, seconds=time.perf_counter() - start,
                           error=traceback.format_exc())
            )
            continue
        seconds = time.perf_counter() - start
        if raw is None:
            results.append(PartResult(part, Status.MISSING, seconds=seconds))
            continue
        answer = str(raw)
        want = expected.get(part)
        if want is None:
            status = Status.UNCHECKED
        else:
            status = Status.CORRECT if answer == want else Status.WRONG
        results.append(PartResult(part, status, answer, want, seconds))
    return results
