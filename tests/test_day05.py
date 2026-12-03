"""Day 5 on hand-made data."""

from aoc2024.days.day05 import DAY
from aoc2024.engine.day import solve

# Four pages fully ordered; two updates in order, two to fix.
TEXT = "11|22\n11|33\n22|33\n33|44\n11|44\n22|44\n\n11,22,33\n33,22,11\n22,44,33,11,11\n11,33,44\n"


def test_answers() -> None:
    assert tuple(solve(part, TEXT).answer for part in DAY.parts) == (55, 44)
