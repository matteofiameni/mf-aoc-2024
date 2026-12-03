"""Day 6 on hand-made data."""

from aoc2024.days.day06 import DAY
from aoc2024.engine.day import solve

# An 8 by 8 lab with a handful of walls.
TEXT = "...#....\n.......#\n........\n.#......\n......#.\n...^....\n#.......\n.....#..\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (16, 4)
