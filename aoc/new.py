from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from aoc import YEAR
from aoc.days import DAYS_DIR, ROOT, Day, day_dir
from aoc.fetch import UNLOCK_TZ, ensure_input, ensure_puzzle

SOLUTION_STUB = '''\
def part1(data):
    return None


def part2(data):
    return None
'''

ANSWERS_TEMPLATE = """\
[example]
# part1 =
# part2 =

[input]
# part1 =
# part2 =
"""

TEMPLATES = {
    "solution.py": SOLUTION_STUB,
    "answers.toml": ANSWERS_TEMPLATE,
    "example.txt": "",
}


def scaffold(number: int, days_dir: Path = DAYS_DIR, fetch: bool = True) -> list[Path]:
    """Create any missing files for a day. Existing files are left untouched,
    except puzzle.md, which is downloaded again until it includes part two."""
    day = Day(number, day_dir(number, days_dir))
    day.path.mkdir(parents=True, exist_ok=True)
    created = []
    for name, content in TEMPLATES.items():
        path = day.path / name
        if not path.exists():
            path.write_text(content)
            created.append(path)
    if not fetch:
        return created
    had_input = day.data_path("input").is_file()
    if not had_input and ensure_input(day) is not None:
        created.append(day.data_path("input"))
    puzzle = day.path / "puzzle.md"
    before = puzzle.read_text() if puzzle.is_file() else None
    if ensure_puzzle(day) is not None and puzzle.read_text() != before:
        created.append(puzzle)
    return created


def _today() -> int | None:
    now = datetime.now(UNLOCK_TZ)
    return now.day if (now.year, now.month) == (YEAR, 12) else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m aoc.new", description="Create the files for a day.")
    parser.add_argument("day", nargs="?", type=int, help="day number (default: today's puzzle)")
    parser.add_argument("--no-fetch", action="store_true", help="don't download input.txt or puzzle.md")
    args = parser.parse_args(argv)

    number = args.day if args.day is not None else _today()
    if number is None:
        parser.error("no puzzle today; pass a day number")
    if not 1 <= number <= 25:
        parser.error("day must be between 1 and 25")

    created = scaffold(number, fetch=not args.no_fetch)
    folder = day_dir(number).relative_to(ROOT)
    if created:
        for path in created:
            if path.name in TEMPLATES:
                print(f"Created {path.relative_to(ROOT)}")
    else:
        print(f"{folder} already has everything")
    return 0


if __name__ == "__main__":
    sys.exit(main())
