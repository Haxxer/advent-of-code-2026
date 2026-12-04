# Advent of Code 2026

My solutions to [Advent of Code 2026](https://adventofcode.com/2026), written in Python by hand.

AI agents in this repo act as tutors only. See [AGENTS.md](AGENTS.md).

## Setup

```sh
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

To download inputs automatically, put your adventofcode.com `session` cookie in a `.session` file at the repo root, or in the `AOC_SESSION` environment variable. The harness downloads each input once, after the puzzle unlocks, and never again.

## Starting a day

```sh
.venv/bin/python -m aoc.new            # today's puzzle
.venv/bin/python -m aoc.new 4          # day 4
.venv/bin/python -m aoc.new 4 --no-fetch
```

Creates `days/NN/` with a `solution.py` stub, an `answers.toml` template and an empty `example.txt`. Once the day has unlocked, it also downloads `input.txt` and the puzzle text as `puzzle.md`. Existing files are left untouched, except `puzzle.md`: rerun after solving part 1 to add part 2 to it.

## Layout

```
days/
  01/
    solution.py    # defines part1(data) and part2(data)
    answers.toml   # expected answers (optional)
    input.txt      # gitignored, downloaded automatically
    example.txt    # gitignored, pasted from the puzzle text
    puzzle.md      # gitignored, downloaded automatically
```

### Solution contract

`solution.py` defines `part1(data)` and/or `part2(data)`. Each receives the full file contents as a single string, exactly as read from disk, and returns the answer. A missing function, or one that returns `None`, counts as not implemented.

### answers.toml

Each table name is a data file in the same folder, without `.txt`. Values can be numbers or strings.

```toml
[example]        # checked against example.txt
part1 = 142

[example2]       # checked against example2.txt
part2 = 281

[input]          # checked against input.txt
part1 = 54331
```

## Running

```sh
.venv/bin/python -m aoc                # every day, in order, on input.txt
.venv/bin/python -m aoc 3 4            # only days 3 and 4
.venv/bin/python -m aoc 3 -f example   # day 3 on example.txt
.venv/bin/python -m aoc --no-fetch     # never download
```

Markers: `✓` matches answers.toml, `✗` doesn't, `?` has no expected answer, `!` raised an exception, `-` not implemented. Exits non-zero on any `✗` or `!`.

## Testing

```sh
.venv/bin/pytest                      # everything
.venv/bin/pytest -k day03             # one day
.venv/bin/pytest -k example           # examples only
```

`tests/test_days.py` creates one test per entry in every `answers.toml`, in day order. Missing data files and unimplemented parts are skipped. `tests/test_harness.py` tests the harness itself.

Puzzle inputs and puzzle text are not committed, per the [Advent of Code FAQ](https://adventofcode.com/2026/about).
