"""One test per (day, data file, part) listed in each day's answers.toml, in day order."""

import pytest

from aoc.days import discover
from aoc.runner import Status, run_day

CASES = [
    pytest.param(day, name, part, id=f"day{day.number:02d}-{name}-{part}")
    for day in discover()
    for name, parts in day.expected().items()
    for part in parts
]

_cache: dict[tuple[int, str], list] = {}


def _results(day, name):
    key = (day.number, name)
    if key not in _cache:
        _cache[key] = run_day(day, name)
    return _cache[key]


@pytest.mark.parametrize(("day", "name", "part"), CASES)
def test_answer(day, name, part):
    results = _results(day, name)
    if results is None:
        pytest.skip(f"{day.data_path(name).name} not available")
    result = next(r for r in results if r.part == part)
    if result.status is Status.MISSING:
        pytest.skip(f"{part} not implemented")
    if result.status is Status.ERROR:
        pytest.fail(result.error, pytrace=False)
    assert result.answer == result.expected
