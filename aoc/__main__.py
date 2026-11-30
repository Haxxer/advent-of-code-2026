from __future__ import annotations

import argparse
import sys

from aoc.days import Day, day_dir, discover
from aoc.runner import Status, run_day


def _format_time(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds * 1000:8.1f} ms"
    return f"{seconds:8.2f} s "


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m aoc", description="Run Advent of Code solutions in day order.")
    parser.add_argument("days", nargs="*", type=int, help="day numbers to run (default: all)")
    parser.add_argument("-f", "--file", default="input",
                        help="data file name in the day folder, without .txt (default: input)")
    parser.add_argument("--no-fetch", action="store_true", help="never download missing inputs")
    args = parser.parse_args(argv)

    if args.days:
        days = [Day(n, day_dir(n)) for n in sorted(set(args.days))]
        missing = [d for d in days if not d.solution_path.is_file()]
        for d in missing:
            print(f"Day {d.number:02d}: days/{d.number:02d}/solution.py not found", file=sys.stderr)
        days = [d for d in days if d not in missing]
    else:
        days = discover()
        if not days:
            print("No solutions found in days/NN/solution.py", file=sys.stderr)

    failed = False
    total = 0.0
    for day in days:
        print(f"Day {day.number:02d} [{args.file}]")
        results = run_day(day, args.file, fetch=not args.no_fetch)
        if results is None:
            print(f"  skipped: {day.data_path(args.file).name} not found")
            continue
        for r in results:
            total += r.seconds
            line = f"  {r.status.value} {r.part}"
            if r.status is Status.MISSING:
                print(f"{line}  not implemented")
                continue
            if r.status is Status.ERROR:
                failed = True
                print(f"{line}  raised an exception:")
                print("    " + r.error.rstrip().replace("\n", "\n    "))
                continue
            line += f"  {_format_time(r.seconds)}  {r.answer}"
            if r.status is Status.WRONG:
                failed = True
                line += f"  (expected {r.expected})"
            print(line)

    if len(days) > 1:
        print(f"Total {_format_time(total).strip()}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
