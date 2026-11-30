from __future__ import annotations

import importlib.util
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
DAYS_DIR = ROOT / "days"
PARTS = ("part1", "part2")


@dataclass(frozen=True)
class Day:
    number: int
    path: Path

    @property
    def solution_path(self) -> Path:
        return self.path / "solution.py"

    @property
    def answers_path(self) -> Path:
        return self.path / "answers.toml"

    def data_path(self, name: str = "input") -> Path:
        return self.path / f"{name}.txt"

    def load(self) -> ModuleType:
        """Import solution.py fresh, so each run sees the latest edits."""
        module_name = f"day{self.number:02d}"
        spec = importlib.util.spec_from_file_location(module_name, self.solution_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load {self.solution_path}")
        module = importlib.util.module_from_spec(spec)
        # Registered before exec so dataclasses and pickling inside solutions can find the module.
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module

    def expected(self) -> dict[str, dict[str, str]]:
        """Map of data file name -> {part: expected answer}, read from answers.toml."""
        if not self.answers_path.is_file():
            return {}
        with self.answers_path.open("rb") as fh:
            data = tomllib.load(fh)
        return {
            name: {part: str(value) for part, value in table.items() if part in PARTS}
            for name, table in data.items()
            if isinstance(table, dict)
        }


def day_dir(number: int, days_dir: Path = DAYS_DIR) -> Path:
    return days_dir / f"{number:02d}"


def discover(days_dir: Path = DAYS_DIR) -> list[Day]:
    """All days with a solution.py, in day order."""
    if not days_dir.is_dir():
        return []
    days = [
        Day(int(p.name), p)
        for p in days_dir.iterdir()
        if p.is_dir() and p.name.isdigit() and (p / "solution.py").is_file()
    ]
    return sorted(days, key=lambda d: d.number)
