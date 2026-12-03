"""Day 4: Ceres Search. A word search, read outwards from each first letter."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

WORD = "XMAS"
# The eight compass directions, with the arrow the dashboard shows for each.
DIRECTIONS = (
    (-1, 0, "↑"),
    (-1, 1, "↗"),
    (0, 1, "→"),
    (1, 1, "↘"),
    (1, 0, "↓"),
    (1, -1, "↙"),
    (0, -1, "←"),
    (-1, -1, "↖"),
)


def cell(source: Source, row: int, col: int) -> Span:
    offset = source.starts[row] + col
    return Span(offset, offset + 1)


def grid(source: Source) -> list[str]:
    return [line.value for line in source.lines()]


def xmas(source: Source, t: Tracer) -> int:
    rows = grid(source)
    height, width = len(rows), len(rows[0])
    found = 0
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != WORD[0]:
                continue
            t.at("start", cell(source, r, c), row=r, col=c)
            for dr, dc, arrow in DIRECTIONS:
                # Only the letters that exist are compared, so a word cut by the edge
                # simply fails and its spans stay on the grid.
                spans: list[Span] = []
                letters = ""
                for i in range(len(WORD)):
                    rr, cc = r + i * dr, c + i * dc
                    if not (0 <= rr < height and 0 <= cc < width):
                        break
                    spans.append(cell(source, rr, cc))
                    letters += rows[rr][cc]
                t.at("spell", *spans, direction=arrow, read=letters)
                if letters == WORD:
                    found += 1
                    t.at("count", *spans, found=found)
                else:
                    t.at("miss", *spans, found=found)
    t.at("answer", found=found)
    return found


def crosses(source: Source, t: Tracer) -> int:
    rows = grid(source)
    found = 0
    # An A on the border has no full diagonal through it, so only inner cells are centres.
    for r in range(1, len(rows) - 1):
        for c in range(1, len(rows[0]) - 1):
            if rows[r][c] != "A":
                continue
            centre = cell(source, r, c)
            t.at("centre", centre, row=r, col=c)
            down = rows[r - 1][c - 1] + rows[r + 1][c + 1]
            ends = (cell(source, r - 1, c - 1), cell(source, r + 1, c + 1))
            t.at("down", centre, *ends, ends=down)
            if down not in ("MS", "SM"):
                t.at("miss", centre, *ends, found=found)
                continue
            up = rows[r + 1][c - 1] + rows[r - 1][c + 1]
            ends = (cell(source, r + 1, c - 1), cell(source, r - 1, c + 1))
            t.at("up", centre, *ends, ends=up)
            if up in ("MS", "SM"):
                found += 1
                t.at("count", centre, *ends, found=found)
            else:
                t.at("half", centre, *ends, found=found)
    t.at("answer", found=found)
    return found


PART1 = Part(
    "Count every XMAS in the grid, in all eight directions, overlaps included.",
    Flow(
        (
            Loop(
                "xs",
                "For each X in the grid",
                (
                    Step("start", "Start a word at this X"),
                    Loop(
                        "directions",
                        "For each of the eight directions",
                        (
                            Branch(
                                "spell",
                                "Do the next letters spell MAS?",
                                yes=(Step("count", "Count the word"),),
                                no=(Step("miss", "Try the next direction"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Words found"),
        )
    ),
    xmas,
)

PART2 = Part(
    "Count the A's crossed by two diagonal MAS, each readable either way.",
    Flow(
        (
            Loop(
                "as",
                "For each A off the border",
                (
                    Step("centre", "Take it as the centre of an X"),
                    Branch(
                        "down",
                        "Is ↘ an M and an S around it?",
                        yes=(
                            Branch(
                                "up",
                                "Is ↗ an M and an S too?",
                                yes=(Step("count", "Count the cross"),),
                                no=(Step("half", "Only one diagonal: skip"),),
                            ),
                        ),
                        no=(Step("miss", "No diagonal: skip"),),
                    ),
                ),
            ),
            end("answer", "Crosses found"),
        )
    ),
    crosses,
)


def sample(seed: int = 4, rows: int = 24, cols: int = 32) -> str:
    """A grid of X, M, A and S with some words and crosses planted on purpose."""
    rng = random.Random(seed)
    grid = [[rng.choice(WORD) for _ in range(cols)] for _ in range(rows)]
    for _ in range(12):
        dr, dc, _ = rng.choice(DIRECTIONS)
        r, c = rng.randrange(3, rows - 3), rng.randrange(3, cols - 3)
        for i, char in enumerate(WORD):
            grid[r + i * dr][c + i * dc] = char
    for _ in range(6):
        r, c = rng.randrange(1, rows - 1), rng.randrange(1, cols - 1)
        down, up = rng.choice(("MS", "SM")), rng.choice(("MS", "SM"))
        grid[r][c] = "A"
        grid[r - 1][c - 1], grid[r + 1][c + 1] = down
        grid[r + 1][c - 1], grid[r - 1][c + 1] = up
    return "".join("".join(row) + "\n" for row in grid)


DAY = Day(4, "Ceres Search", (PART1, PART2), sample)
