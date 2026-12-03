from aoc2024.days.day17 import DAY
from aoc2024.engine.day import solve

PROGRAM = """\
Register A: 1234
Register B: 0
Register C: 0

Program: 2,4,1,2,7,5,4,1,1,3,5,5,0,3,3,0
"""


def test_output_and_self_printing_register() -> None:
    assert tuple(solve(part, PROGRAM).answer for part in DAY.parts) == (
        "1,1,3,1",
        37221261688308,
    )
