"""Day 12: Garden Groups. Flood each region, then price its fence by length or by sides."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

type Cell = tuple[int, int]
type Fence = tuple[int, int, int]

# Clockwise, so that STEPS[(d + 1) % 4] runs along a fence facing STEPS[d].
STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def price(source: Source, t: Tracer, by_sides: bool) -> int:
    grid = [line.value for line in source.lines()]
    rows, cols = len(grid), len(grid[0])

    def span(cell: Cell) -> Span:
        offset = source.starts[cell[0]] + cell[1]
        return Span(offset, offset + 1)

    seen: set[Cell] = set()
    total = 0
    regions = 0
    for r in range(rows):
        for c in range(cols):
            if (r, c) in seen:
                continue
            plant = grid[r][c]
            regions += 1
            t.at("seed", span((r, c)), plant=plant, region=regions)
            seen.add((r, c))
            todo = [(r, c)]
            area = 0
            # A fence piece is a plot plus the direction in which its neighbour is foreign.
            fences: set[Fence] = set()
            while todo:
                y, x = todo.pop()
                area += 1
                for d, (dy, dx) in enumerate(STEPS):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == plant:
                        if (ny, nx) not in seen:
                            seen.add((ny, nx))
                            todo.append((ny, nx))
                    else:
                        fences.add((y, x, d))
                t.at("grow", span((y, x)), area=area, fences=len(fences))
            if not by_sides:
                total += area * len(fences)
                t.at("price", span((r, c)), area=area, perimeter=len(fences), total=total)
                continue
            sides = 0
            # Along each side exactly one piece has no neighbour "behind" it: count those.
            for y, x, d in sorted(fences):
                dy, dx = STEPS[(d + 1) % 4]
                t.at("corner", span((y, x)), facing="^>v<"[d])
                if (y - dy, x - dx, d) in fences:
                    t.at("along", span((y, x)), sides=sides)
                else:
                    sides += 1
                    t.at("side", span((y, x)), sides=sides)
            total += area * sides
            t.at("price", span((r, c)), area=area, sides=sides, total=total)
    t.at("answer", total=total)
    return total


def perimeter(source: Source, t: Tracer) -> int:
    return price(source, t, by_sides=False)


def sides(source: Source, t: Tracer) -> int:
    return price(source, t, by_sides=True)


SEED = Step("seed", "Start a region at a new plot")
FLOOD = Loop(
    "flood",
    "Until the region stops growing",
    (Step("grow", "Take a plot, note its foreign edges"),),
)

PART1 = Part(
    "Price every region at area times perimeter and add the prices up.",
    Flow(
        (
            Loop(
                "plots",
                "For each plot not yet in a region",
                (SEED, FLOOD, Step("price", "Add area × perimeter")),
            ),
            end("answer", "Total fence price"),
        )
    ),
    perimeter,
)

PART2 = Part(
    "Price every region at area times its number of straight sides instead.",
    Flow(
        (
            Loop(
                "plots",
                "For each plot not yet in a region",
                (
                    SEED,
                    FLOOD,
                    Loop(
                        "fences",
                        "For each piece of fence",
                        (
                            Branch(
                                "corner",
                                "Is it the first piece of its side?",
                                yes=(Step("side", "Count a new side"),),
                                no=(Step("along", "Same side as the piece behind"),),
                            ),
                        ),
                    ),
                    Step("price", "Add area × sides"),
                ),
            ),
            end("answer", "Discounted fence price"),
        )
    ),
    sides,
)


def sample(seed: int = 12, width: int = 36, height: int = 24, kinds: str = "ABCDEFGH") -> str:
    """Blocks of plants whose borders are roughened, leaving ragged regions and enclaves."""
    rng = random.Random(seed)
    grid = [
        [kinds[(y // 6 * 7 + x // 6) % len(kinds)] for x in range(width)] for y in range(height)
    ]
    # Copying a random neighbour over a plot, many times, frays the block borders.
    for _ in range(width * height):
        y, x = rng.randrange(height), rng.randrange(width)
        dy, dx = rng.choice(STEPS)
        if 0 <= y + dy < height and 0 <= x + dx < width:
            grid[y][x] = grid[y + dy][x + dx]
    for _ in range(6):
        grid[rng.randrange(height)][rng.randrange(width)] = rng.choice(kinds)
    return "".join("".join(row) + "\n" for row in grid)


DAY = Day(12, "Garden Groups", (PART1, PART2), sample)
