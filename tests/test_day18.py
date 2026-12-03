from aoc2024.days.day18 import DAY
from aoc2024.engine.day import solve

# A 7 x 7 grid: 7 * 7 * 1024 // 5041 = 9 bytes fall before part 1. Then a wall grows down
# column 3 and the byte at 3,6 closes its last gap.
BYTES = "1,1 5,5 2,4 4,2 0,3 6,1 1,5 5,3 3,0 3,1 3,2 3,4 3,5 3,3 3,6 4,6".replace(" ", "\n") + "\n"


def test_steps_and_cutting_byte() -> None:
    assert tuple(solve(part, BYTES).answer for part in DAY.parts) == (12, "3,6")
