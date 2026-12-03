"""Day 7 on hand-made data."""

from aoc2024.days.day07 import DAY
from aoc2024.engine.day import solve

# One equation per operator, one that never fits, one that needs a join.
TEXT = "40: 4 10\n14: 4 10\n410: 4 10\n52: 2 5 2\n77: 7 7 1\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (54, 541)
