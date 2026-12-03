from aoc2024.days.day10 import DAY
from aoc2024.engine.day import solve

# Two trailheads; the one in the middle reaches the corner 9 along many paths.
MAP = "10123\n23432\n34541\n45610\n56789\n"


def test_scores_and_ratings() -> None:
    assert tuple(solve(part, MAP).answer for part in DAY.parts) == (2, 14)


def test_a_head_with_no_way_up_scores_nothing() -> None:
    assert tuple(solve(part, "05\n55\n").answer for part in DAY.parts) == (0, 0)
