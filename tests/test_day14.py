from aoc2024.days.day14 import DAY
from aoc2024.engine.day import solve

# On the 101 by 103 floor the middle lines are x = 50 and y = 51. The first robot walks onto
# the second at second 1 and leaves it at second 2; after 100 seconds it stands top right.
# The others stay put: two top left, one in each bottom quadrant, one on both middle lines.
ROBOTS = "p=0,0 v=1,0\np=1,0 v=0,0\np=5,5 v=0,0\np=100,102 v=0,0\np=0,102 v=0,0\np=50,51 v=0,0\n"


def test_safety_factor_and_picture() -> None:
    assert tuple(solve(part, ROBOTS).answer for part in DAY.parts) == (2, 2)
