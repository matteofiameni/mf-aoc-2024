from aoc2024.days.day19 import DAY
from aoc2024.engine.day import solve

TOWELS = """\
u, ww, rg, wu, gb, r, uw

uwwrg
wugbr
bbb
rgr
uwu
wwg
"""


def test_possible_designs_and_all_arrangements() -> None:
    assert tuple(solve(part, TOWELS).answer for part in DAY.parts) == (4, 5)
