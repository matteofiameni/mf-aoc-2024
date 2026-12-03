"""Day 8: Resonant Collinearity. Antinodes lie on the line through two same-frequency antennas."""

import random
from collections import defaultdict
from itertools import combinations

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

EMPTY = "."
FREQUENCIES = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

type Point = tuple[int, int]


def cell(source: Source, r: int, c: int) -> Span:
    offset = source.starts[r] + c
    return Span(offset, offset + 1)


def antennas(source: Source, t: Tracer) -> tuple[int, int, dict[str, list[Point]]]:
    """Map size and antenna positions grouped by frequency."""
    rows = [line.value for line in source.lines()]
    groups: defaultdict[str, list[Point]] = defaultdict(list)
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char != EMPTY:
                groups[char].append((r, c))
                t.at("antenna", cell(source, r, c), frequency=char, same=len(groups[char]))
    return len(rows), len(rows[0]), groups


def echo(source: Source, t: Tracer, harmonics: bool) -> int:
    height, width, groups = antennas(source, t)
    marked: set[Point] = set()
    for frequency, points in groups.items():
        for a, b in combinations(points, 2):
            t.at("pair", cell(source, *a), cell(source, *b), frequency=frequency)
            # Each antenna of the pair casts antinodes away from the other one.
            for (ar, ac), (br, bc) in ((a, b), (b, a)):
                dr, dc = br - ar, bc - ac
                # Without harmonics only the point one gap beyond counts; with them the
                # whole ray counts, the antenna itself included.
                r, c = (br, bc) if harmonics else (br + dr, bc + dc)
                while True:
                    inside = 0 <= r < height and 0 <= c < width
                    # A point off the map has no character: show the antenna it came from.
                    point = cell(source, r, c) if inside else cell(source, br, bc)
                    t.at("inside", point, row=r, col=c)
                    if not inside:
                        t.at("off", point, antinodes=len(marked))
                        break
                    marked.add((r, c))
                    t.at("mark", cell(source, r, c), antinodes=len(marked))
                    if not harmonics:
                        break
                    r, c = r + dr, c + dc
    t.at("answer", antinodes=len(marked))
    return len(marked)


def single(source: Source, t: Tracer) -> int:
    return echo(source, t, harmonics=False)


def harmonic(source: Source, t: Tracer) -> int:
    return echo(source, t, harmonics=True)


SCAN = Loop("cells", "For each antenna on the map", (Step("antenna", "Group it by frequency"),))
PAIR = Step("pair", "Take two antennas of one frequency")

PART1 = Part(
    "Count the map cells that sit one gap beyond either antenna of a same-frequency pair.",
    Flow(
        (
            SCAN,
            Loop(
                "pairs",
                "For each pair of the same frequency",
                (
                    PAIR,
                    Loop(
                        "ends",
                        "For each antenna of the pair",
                        (
                            Branch(
                                "inside",
                                "Is the cell one gap beyond on the map?",
                                yes=(Step("mark", "Mark it as an antinode"),),
                                no=(Step("off", "Off the map: nothing"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Distinct antinodes"),
        )
    ),
    single,
)

PART2 = Part(
    "Count the map cells on any line through two same-frequency antennas, at whole gaps.",
    Flow(
        (
            SCAN,
            Loop(
                "pairs",
                "For each pair of the same frequency",
                (
                    PAIR,
                    Loop(
                        "rays",
                        "From each antenna, gap after gap",
                        (
                            Branch(
                                "inside",
                                "Still on the map?",
                                yes=(Step("mark", "Mark it as an antinode"),),
                                no=(Step("off", "Off the map: next ray"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Distinct antinodes with harmonics"),
        )
    ),
    harmonic,
)


def sample(seed: int = 8, size: int = 30, frequencies: int = 6) -> str:
    """A square map with a few antennas of each of a handful of frequencies."""
    rng = random.Random(seed)
    grid = [[EMPTY] * size for _ in range(size)]
    for frequency in rng.sample(FREQUENCIES, frequencies):
        for _ in range(rng.randint(2, 5)):
            grid[rng.randrange(size)][rng.randrange(size)] = frequency
    return "".join("".join(row) + "\n" for row in grid)


DAY = Day(8, "Resonant Collinearity", (PART1, PART2), sample)
