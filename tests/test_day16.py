from aoc2024.days.day16 import DAY
from aoc2024.engine.day import solve

# Two corridors joined by three passages: two turns are unavoidable, and two routes tie.
MAZE = """\
#######
#....E#
#.#.#.#
#.....#
#S#.#.#
#######
"""


def test_lowest_score_and_tiles_on_best_paths() -> None:
    assert tuple(solve(part, MAZE).answer for part in DAY.parts) == (2007, 8)
