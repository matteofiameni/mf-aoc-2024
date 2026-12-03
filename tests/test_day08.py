"""Day 8 on hand-made data."""

from aoc2024.days.day08 import DAY
from aoc2024.engine.day import solve

# Two frequencies: one pair casts a single antinode in bounds.
TEXT = "......\n..a...\n......\n...a..\n......\n.b..b.\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (1, 4)
