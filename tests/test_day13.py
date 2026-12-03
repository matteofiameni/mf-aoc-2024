from aoc2024.days.day13 import DAY
from aoc2024.engine.day import solve

MACHINES = (
    # 6 presses of each button: 24 tokens nearby.
    "Button A: X+20, Y+10\nButton B: X+5, Y+15\nPrize: X=150, Y=150\n\n"
    # No whole number of presses lands here.
    "Button A: X+30, Y+12\nButton B: X+10, Y+40\nPrize: X=7, Y=9\n\n"
    # Too far for 100 presses, reachable once the prize moves 10^13 away.
    "Button A: X+40, Y+11\nButton B: X+13, Y+37\nPrize: X=10000000013, Y=9999999987\n"
)


def test_tokens_near_and_far() -> None:
    assert tuple(solve(part, MACHINES).answer for part in DAY.parts) == (24, 1600000000024)


def test_press_limit_applies_to_part_one_only() -> None:
    # 101 presses of A alone: whole and non-negative, but over the limit.
    machine = "Button A: X+1, Y+2\nButton B: X+3, Y+1\nPrize: X=101, Y=202\n"
    assert solve(DAY.parts[0], machine).answer == 0
