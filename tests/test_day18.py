from aoc2024.days.day18 import DAY, FALLEN, SIZE
from aoc2024.engine.day import solve


def lines(cells: list[tuple[int, int]]) -> str:
    return "".join(f"{x},{y}\n" for x, y in cells)


# Two walls on the 71 x 71 grid: column 20 open only at the bottom, column 50 only at the top.
# The way out zigzags through both gaps: 90 + 100 + 90 steps. Filler bytes stay off that way
# so that exactly the first kilobyte has fallen; then the byte at 20,70 closes the first gap.
WALLS = [(20, y) for y in range(SIZE)] + [(50, y) for y in range(1, SIZE + 1)]
FILLER = (
    [(x, y) for x in range(60, 70) for y in range(SIZE)]
    + [(x, y) for x in range(1, 19) for y in range(10)]
    + [(x, 0) for x in range(21, 25)]
)
BYTES = WALLS + FILLER + [(20, SIZE), (10, 40)]


def test_steps_and_cutting_byte() -> None:
    assert len(WALLS + FILLER) == FALLEN
    assert len(set(BYTES)) == len(BYTES)
    assert tuple(solve(part, lines(BYTES)).answer for part in DAY.parts) == (280, "20,70")


def test_sample_is_cut_after_the_first_kilobyte() -> None:
    text = DAY.sample()
    assert len(text.splitlines()) > FALLEN
    assert all(int(v) <= SIZE for line in text.splitlines() for v in line.split(","))
