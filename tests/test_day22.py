from aoc2024.days.day22 import DAY, pattern
from aoc2024.engine.day import solve


def test_answers() -> None:
    text = "5\n77\n1234\n99999\n"
    assert [solve(part, text).answer for part in DAY.parts] == [42111744, 25]


def test_pattern_reads_back_the_four_changes() -> None:
    changes = (-9, 0, 3, 9)
    key = 0
    for change in changes:
        key = key << 5 | (change + 9)
    assert pattern(key) == "-9,0,3,9"
