"""Day 1: Historian Hysteria. Two columns of location IDs, compared after sorting."""

import random
from collections import Counter

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer


def read(source: Source, t: Tracer) -> tuple[list[Token[int]], list[Token[int]]]:
    left: list[Token[int]] = []
    right: list[Token[int]] = []
    for line in source.lines():
        a, b = source.ints(line.span)
        left.append(a)
        right.append(b)
        t.at("read", a.span, b.span, left=a.value, right=b.value, pairs=len(left))
    return left, right


def distance(source: Source, t: Tracer) -> int:
    left, right = read(source, t)
    left.sort(key=lambda token: token.value)
    right.sort(key=lambda token: token.value)
    t.at("sort", smallest_left=left[0].value, smallest_right=right[0].value)
    total = 0
    for a, b in zip(left, right, strict=True):
        gap = abs(a.value - b.value)
        total += gap
        t.at("add", a.span, b.span, left=a.value, right=b.value, distance=gap, total=total)
    t.at("answer", total=total)
    return total


def similarity(source: Source, t: Tracer) -> int:
    left, right = read(source, t)
    counts: Counter[int] = Counter()
    for b in right:
        counts[b.value] += 1
        t.at("count", b.span, id=b.value, count=counts[b.value])
    total = 0
    for a in left:
        times = counts[a.value]
        t.at("lookup", a.span, id=a.value, count=times)
        if times:
            total += a.value * times
            t.at("add", a.span, score=a.value * times, total=total)
        else:
            t.at("skip", a.span, total=total)
    t.at("answer", total=total)
    return total


READ = Loop("lines", "For each line", (Step("read", "Read the left and right ID"),))

PART1 = Part(
    "Pair the smallest IDs of each column, then the next ones, and add up how far apart they are.",
    Flow(
        (
            READ,
            Step("sort", "Sort each column on its own"),
            Loop("pairs", "For each pair, smallest first", (Step("add", "Add |left − right|"),)),
            end("answer", "Total distance"),
        )
    ),
    distance,
)

PART2 = Part(
    "Multiply each left ID by how often it appears on the right, and add the products up.",
    Flow(
        (
            READ,
            Loop("right", "For each right ID", (Step("count", "Count it in a table"),)),
            Loop(
                "left",
                "For each left ID",
                (
                    Branch(
                        "lookup",
                        "Does it appear on the right?",
                        yes=(Step("add", "Add ID × count"),),
                        no=(Step("skip", "Add nothing"),),
                    ),
                ),
            ),
            end("answer", "Similarity score"),
        )
    ),
    similarity,
)


def sample(seed: int = 1, rows: int = 60) -> str:
    """Two columns of five-digit IDs; some IDs repeat so that part 2 has matches."""
    rng = random.Random(seed)
    pool = [rng.randint(10_000, 99_999) for _ in range(rows // 2)]
    left = [
        rng.choice(pool) if rng.random() < 0.6 else rng.randint(10_000, 99_999) for _ in range(rows)
    ]
    right = [
        rng.choice(pool) if rng.random() < 0.5 else rng.randint(10_000, 99_999) for _ in range(rows)
    ]
    return "".join(f"{a}   {b}\n" for a, b in zip(left, right, strict=True))


DAY = Day(1, "Historian Hysteria", (PART1, PART2), sample)
