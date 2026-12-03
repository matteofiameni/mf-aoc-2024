"""Day 15: Warehouse Woes. A robot shoves boxes; a push moves everything it touches, or nothing."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

type Cell = tuple[int, int]

STEPS = {"^": (-1, 0), "v": (1, 0), "<": (0, -1), ">": (0, 1)}
WIDE = {"#": "##", "O": "[]", ".": "..", "@": "@."}


def warehouse(source: Source, t: Tracer, wide: bool) -> int:
    lines = list(source.lines())
    blank = next(i for i, line in enumerate(lines) if not line.value)
    grid = [list(line.value) for line in lines[:blank]]
    orders = [
        (char, Span(line.span.start + i, line.span.start + i + 1))
        for line in lines[blank + 1 :]
        for i, char in enumerate(line.value)
    ]
    scale = 2 if wide else 1

    def span(cell: Cell) -> Span:
        # Positions on the wide map fall back on the input tile they were widened from.
        offset = source.starts[cell[0]] + cell[1] // scale
        return Span(offset, offset + 1)

    r, c = next((y, x) for y, row in enumerate(grid) for x, ch in enumerate(row) if ch == "@")
    t.at("map", span((r, c)), rows=len(grid), cols=len(grid[0]), moves=len(orders))
    if wide:
        grid = [list("".join(WIDE[ch] for ch in row)) for row in grid]
        c *= 2
        t.at("widen", span((r, c)), cols=len(grid[0]))

    for move, where in orders:
        dr, dc = STEPS[move]
        # Gather every tile the push reaches, wave by wave: a wide box pushed up or down
        # drags its other half, which may hit boxes the first half did not.
        front = [(r, c)]
        moving: list[Cell] = []
        seen: set[Cell] = set()
        blocked = False
        while front and not blocked:
            ahead: list[Cell] = []
            for y, x in front:
                if (y, x) in seen:
                    continue
                seen.add((y, x))
                moving.append((y, x))
                ny, nx = y + dr, x + dc
                tile = grid[ny][nx]
                if tile == "#":
                    blocked = True
                    break
                if tile == "O":
                    ahead.append((ny, nx))
                elif tile == "[":
                    ahead += [(ny, nx), (ny, nx + 1)]
                elif tile == "]":
                    ahead += [(ny, nx), (ny, nx - 1)]
            front = ahead
        t.at("look", where, span((r, c)), move=move, pushed=len(moving) - 1)
        t.at("free", where, span((r, c)))
        if blocked:
            t.at("stuck", where, span((r, c)), row=r, col=c)
            continue
        # Lift every moving tile before putting any down, so none overwrites another.
        lifted = [grid[y][x] for y, x in moving]
        for y, x in moving:
            grid[y][x] = "."
        for (y, x), tile in zip(moving, lifted, strict=True):
            grid[y + dr][x + dc] = tile
        r, c = r + dr, c + dc
        t.at("shove", where, span((r, c)), row=r, col=c)

    total = 0
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile in "O[":
                total += 100 * y + x
                t.at("gps", span((y, x)), gps=100 * y + x, total=total)
    t.at("answer", total=total)
    return total


def narrow(source: Source, t: Tracer) -> int:
    return warehouse(source, t, wide=False)


def doubled(source: Source, t: Tracer) -> int:
    return warehouse(source, t, wide=True)


MAP = Step("map", "Find the robot on the map")
BOXES = Loop("boxes", "For each box", (Step("gps", "Add 100 × row + column"),))
ANSWER = end("answer", "Sum of the GPS coordinates")


def moves(look: str) -> Loop:
    return Loop(
        "moves",
        "For each move",
        (
            Step("look", look),
            Branch(
                "free",
                "Is there room past every pushed tile?",
                yes=(Step("shove", "Shift robot and pushed boxes one tile"),),
                no=(Step("stuck", "A wall is in the way: stay put"),),
            ),
        ),
    )


PART1 = Part(
    "Play the robot's moves, pushing boxes, and add up the final GPS coordinates of the boxes.",
    Flow((MAP, moves("Collect the boxes in line ahead"), BOXES, ANSWER)),
    narrow,
)

PART2 = Part(
    "Same moves in a warehouse twice as wide, where each box covers two tiles.",
    Flow(
        (
            MAP,
            Step("widen", "Double the width of every tile"),
            moves("Collect pushed boxes, wave by wave"),
            BOXES,
            ANSWER,
        )
    ),
    doubled,
)


def sample(seed: int = 15, width: int = 20, height: int = 12, lines: int = 8) -> str:
    """A walled warehouse with pillars and boxes, then lines of random moves."""
    rng = random.Random(seed)
    grid = [["#"] * width for _ in range(height)]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            roll = rng.random()
            grid[y][x] = "#" if roll < 0.06 else "O" if roll < 0.35 else "."
    grid[height // 2][width // 2] = "@"
    rows = ["".join(row) for row in grid]
    steps = ["".join(rng.choice("^v<>") for _ in range(50)) for _ in range(lines)]
    return "\n".join(rows) + "\n\n" + "\n".join(steps) + "\n"


DAY = Day(15, "Warehouse Woes", (PART1, PART2), sample)
