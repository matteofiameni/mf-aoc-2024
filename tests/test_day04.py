"""Day 4 on hand-made data."""

from aoc2024.days.day04 import DAY
from aoc2024.engine.day import solve

# A 5 by 5 grid with words in several directions and one cross.
TEXT = "XMASX\nMSAMA\nAMASM\nSMSAX\nXSAMX\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (3, 1)
