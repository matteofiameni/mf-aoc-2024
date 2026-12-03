"""Day 10: Hoof It. Trails climb one height at a time, explored level by level from each 0."""

import random
from collections import Counter

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

type Cell = tuple[int, int]

STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def read(source: Source) -> list[str]:
    return [line.value for line in source.lines()]


def climb(source: Source, t: Tracer, rating: bool) -> int:
    grid = read(source)
    rows, cols = len(grid), len(grid[0])

    def span(cell: Cell) -> Span:
        offset = source.starts[cell[0]] + cell[1]
        return Span(offset, offset + 1)

    total = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "0":
                continue
            # Every cell of a level is one height up from the previous level, so walking
            # level by level never revisits a cell; the counter remembers how many distinct
            # trails lead to each cell, which is all part 2 needs.
            ways: Counter[Cell] = Counter({(r, c): 1})
            t.at("start", span((r, c)), row=r, col=c)
            for height in range(1, 10):
                ahead = str(height)
                t.at("climb", *map(span, ways), height=height - 1, cells=len(ways))
                spread: Counter[Cell] = Counter()
                for (y, x), w in ways.items():
                    for dy, dx in STEPS:
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == ahead:
                            spread[ny, nx] += w
                ways = spread
                if not ways:
                    t.at("dead", span((r, c)), height=height - 1)
                    break
                t.at("spread", *map(span, ways), height=height, cells=len(ways))
            found = sum(ways.values()) if rating else len(ways)
            total += found
            t.at("score", *map(span, ways), score=found, total=total)
    t.at("answer", total=total)
    return total


def score(source: Source, t: Tracer) -> int:
    return climb(source, t, rating=False)


def rating(source: Source, t: Tracer) -> int:
    return climb(source, t, rating=True)


def flow(spread: str, tally: str, answer: str) -> Flow:
    return Flow(
        (
            Loop(
                "heads",
                "For each trailhead (a 0)",
                (
                    Step("start", "Start from the trailhead alone"),
                    Loop(
                        "levels",
                        "For heights 1 to 9",
                        (
                            Branch(
                                "climb",
                                "Is a neighbour one step higher?",
                                yes=(Step("spread", spread),),
                                no=(Step("dead", "Dead end: give up on this head"),),
                            ),
                        ),
                    ),
                    Step("score", tally),
                ),
            ),
            end("answer", answer),
        )
    )


PART1 = Part(
    "For every trailhead, count the distinct summits it can reach, and add the counts up.",
    flow("Move to every cell one higher", "Add the summits reached", "Sum of the scores"),
    score,
)

PART2 = Part(
    "For every trailhead, count the distinct trails that end on a summit, and add them up.",
    flow("Carry the number of ways to each cell", "Add the trails that end on a 9", "Ratings"),
    rating,
)


def sample(seed: int = 10, width: int = 32, height: int = 24, trails: int = 14) -> str:
    """Random heights crossed by carved trails that fork and merge on the way up."""
    rng = random.Random(seed)
    grid = [[rng.choice("0123456789") for _ in range(width)] for _ in range(height)]
    for _ in range(trails):
        y, x = rng.randrange(height), rng.randrange(width)
        grid[y][x] = "0"
        path = {(y, x)}
        for level in range(1, 10):
            # Never step back onto the trail being carved, or it would cut itself; a trail
            # sometimes stops early, which leaves a dead end behind it.
            ahead = [
                (y + dy, x + dx)
                for dy, dx in STEPS
                if 0 <= y + dy < height and 0 <= x + dx < width and (y + dy, x + dx) not in path
            ]
            if not ahead or rng.random() < 0.05:
                break
            y, x = rng.choice(ahead)
            path.add((y, x))
            grid[y][x] = str(level)
    return "".join("".join(row) + "\n" for row in grid)


DAY = Day(10, "Hoof It", (PART1, PART2), sample)
