"""Day 9 on hand-made data."""

from aoc2024.days.day09 import DAY
from aoc2024.engine.day import solve

# Three short files and two gaps: block moves and whole-file moves differ.
TEXT = "21304\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (58, 72)
