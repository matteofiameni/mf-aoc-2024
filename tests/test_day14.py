from aoc2024.days.day14 import DAY
from aoc2024.engine.day import solve

# The robots at (6, 4) and (0, 4) set a 7 by 5 floor. The first robot walks onto the second
# at second 1 and leaves it at second 2; the one at (3, 2) sits on both middle lines.
ROBOTS = "p=0,0 v=1,0\np=1,0 v=0,0\np=6,4 v=0,0\np=5,0 v=0,0\np=0,4 v=0,0\np=3,2 v=0,0\n"


def test_safety_factor_and_picture() -> None:
    assert tuple(solve(part, ROBOTS).answer for part in DAY.parts) == (2, 2)
