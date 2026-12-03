from aoc2024.days.day21 import ARROWS, DAY, NUMERIC, paths
from aoc2024.engine.day import solve


def test_answers() -> None:
    text = "318A\n604A\n"
    assert [solve(part, text).answer for part in DAY.parts] == [72996, 87636410149408]


def test_paths_avoid_the_gap() -> None:
    # From 0 to 1 the arm must go up first: going left first would cross the gap.
    assert paths(NUMERIC, "0", "1") == ["^<A"]
    assert paths(ARROWS, "<", "A") == [">>^A"]
    assert paths(ARROWS, "A", "A") == ["A"]
