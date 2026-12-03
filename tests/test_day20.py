from aoc2024.days.day20 import DAY
from aoc2024.engine.day import solve


def hairpin(length: int) -> str:
    """A corridor out, a turn, and a corridor back just below it, one wall apart."""
    wall = "#" * (length + 2)
    return (
        "\n".join(
            (
                wall,
                "#S" + "." * (length - 1) + "#",
                "#" * length + ".#",
                "#E" + "." * (length - 1) + "#",
                wall,
            )
        )
        + "\n"
    )


def test_cheats_through_the_middle_wall() -> None:
    assert tuple(solve(part, hairpin(62)).answer for part in DAY.parts) == (12, 144)
