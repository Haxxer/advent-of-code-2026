"""Tests for the harness itself, using throwaway days in a temp folder."""

from datetime import datetime, timezone

from aoc import fetch
from aoc.days import discover
from aoc.new import scaffold
from aoc.puzzle import puzzle_complete, puzzle_to_markdown
from aoc.runner import Status, run_day

STUB = """
def part1(data):
    return len(data.splitlines())

def part2(data):
    raise ValueError("boom")
"""


def make_day(root, number, solution=STUB, files=None, answers=None):
    folder = root / f"{number:02d}"
    folder.mkdir(parents=True)
    (folder / "solution.py").write_text(solution)
    for name, text in (files or {}).items():
        (folder / f"{name}.txt").write_text(text)
    if answers:
        (folder / "answers.toml").write_text(answers)
    return folder


def test_discover_sorts_and_ignores_non_days(tmp_path):
    make_day(tmp_path, 10)
    make_day(tmp_path, 2)
    (tmp_path / "notes").mkdir()
    (tmp_path / "03").mkdir()
    assert [d.number for d in discover(tmp_path)] == [2, 10]


def test_run_day_checks_answers(tmp_path):
    make_day(tmp_path, 1, files={"example": "a\nb\nc\n"},
             answers='[example]\npart1 = 3\n')
    (day,) = discover(tmp_path)
    p1, p2 = run_day(day, "example")
    assert (p1.status, p1.answer) == (Status.CORRECT, "3")
    assert p2.status is Status.ERROR and "boom" in p2.error


def test_run_day_flags_wrong_answer(tmp_path):
    make_day(tmp_path, 1, files={"example": "a\n"}, answers='[example]\npart1 = "2"\n')
    (day,) = discover(tmp_path)
    p1, _ = run_day(day, "example")
    assert p1.status is Status.WRONG and p1.expected == "2"


def test_run_day_missing_file_and_parts(tmp_path):
    make_day(tmp_path, 1, solution="def part1(data):\n    return None\n", files={"example": ""})
    (day,) = discover(tmp_path)
    assert run_day(day, "nope") is None
    p1, p2 = run_day(day, "example")
    assert p1.status is Status.MISSING and p2.status is Status.MISSING


def test_scaffold_creates_runnable_day_and_keeps_existing_files(tmp_path):
    folder = tmp_path / "04"
    folder.mkdir()
    (folder / "solution.py").write_text("def part1(data):\n    return 7\n")

    created = scaffold(4, tmp_path, fetch=False)

    assert sorted(p.name for p in created) == ["answers.toml", "example.txt"]
    assert "return 7" in (folder / "solution.py").read_text()
    (day,) = discover(tmp_path)
    assert day.expected() == {"example": {}, "input": {}}
    assert scaffold(4, tmp_path, fetch=False) == []


def test_scaffold_stub_counts_as_not_implemented(tmp_path):
    scaffold(5, tmp_path, fetch=False)
    (day,) = discover(tmp_path)
    assert [r.status for r in run_day(day, "example")] == [Status.MISSING, Status.MISSING]


PAGE = """<html><body><main>
<article class="day-desc"><h2>--- Day 9: Test ---</h2>
<p>Go <a href="/2026/day/8">back</a> and find the <em>total</em> of <code>abc</code>.</p>
<pre><code>12
<em>34</em>
</code></pre>
<ul><li>A <code><em>42</em></code> here.</li></ul>
</article>
<p>Your puzzle answer was <code>1</code>.</p>
<article class="day-desc"><h2 id="part2">--- Part Two ---</h2><p>More.</p></article>
</main></body></html>"""


def test_puzzle_to_markdown():
    assert puzzle_to_markdown(PAGE) == (
        "## --- Day 9: Test ---\n\n"
        "Go [back](https://adventofcode.com/2026/day/8) and find the *total* of `abc`.\n\n"
        "```\n12\n34\n```\n\n"
        "- A **`42`** here.\n\n"
        "## --- Part Two ---\n\nMore.\n"
    )
    assert puzzle_complete(puzzle_to_markdown(PAGE))
    assert not puzzle_complete(puzzle_to_markdown(PAGE.split('<article class="day-desc"><h2 id')[0]))
    assert puzzle_to_markdown("<html></html>") == ""


def test_ensure_puzzle_refetches_until_part_two(tmp_path, monkeypatch):
    make_day(tmp_path, 9)
    (day,) = discover(tmp_path)
    (day.path / "puzzle.md").write_text("## --- Day 9 ---\n")
    calls = []
    monkeypatch.setattr(fetch, "_download", lambda *a: calls.append(a) or PAGE.encode())

    fetch.ensure_puzzle(day)
    fetch.ensure_puzzle(day)

    assert len(calls) == 1
    assert puzzle_complete((day.path / "puzzle.md").read_text())


def test_unlock_time():
    before = datetime(2026, 12, 1, 4, 59, tzinfo=timezone.utc)
    after = datetime(2026, 12, 1, 5, 0, tzinfo=timezone.utc)
    assert not fetch.is_unlocked(1, before)
    assert fetch.is_unlocked(1, after)
