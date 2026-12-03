from aoc2024.days.day15 import DAY
from aoc2024.engine.day import solve

WAREHOUSE = "#######\n#..O..#\n#.OO@.#\n#..O..#\n#.....#\n#######\n\n<<^<v\nv<<^^\n"


def test_gps_sums_narrow_and_wide() -> None:
    assert tuple(solve(part, WAREHOUSE).answer for part in DAY.parts) == (809, 818)


def test_a_wall_stops_the_whole_push() -> None:
    blocked = "#####\n#O@.#\n#####\n\n<\n"
    assert solve(DAY.parts[0], blocked).answer == 101
