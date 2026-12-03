from aoc2024.days.day12 import DAY
from aoc2024.engine.day import solve

# An L of A, a hook of B, a bar of C and a lone A in the corner.
GARDEN = "AAB\nABB\nCCB\nACC\n"


def test_prices_by_perimeter_and_by_sides() -> None:
    assert tuple(solve(part, GARDEN).answer for part in DAY.parts) == (108, 86)


def test_a_square_has_four_sides() -> None:
    assert tuple(solve(part, "XX\nXX\n").answer for part in DAY.parts) == (32, 16)
