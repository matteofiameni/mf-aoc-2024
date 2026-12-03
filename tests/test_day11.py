from aoc2024.days.day11 import DAY
from aoc2024.engine.day import solve


def test_counts_after_25_and_75_blinks() -> None:
    answers = tuple(solve(part, "0 7 10 99 2024\n").answer for part in DAY.parts)
    assert answers == (154814, 184925193934661)


def test_a_lone_zero_after_25_blinks() -> None:
    # 0 → 1 → 2024 → 20 24 → 2 0 2 4: the zero comes back, so the count keeps growing.
    assert solve(DAY.parts[0], "0\n").answer == 19778
