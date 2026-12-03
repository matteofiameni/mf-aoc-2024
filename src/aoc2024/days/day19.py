"""Day 19: Linen Layout. Ways to tile each design with towels, counted from its end backwards."""

import random
import re

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import NullTracer, Tracer

_WORD = re.compile(r"[a-z]+")


def read(source: Source, t: Tracer) -> tuple[dict[str, Span], int, list[Token[str]]]:
    """The towels with where each is listed, the longest towel, and the designs."""
    lines = list(source.lines())
    head = lines[0]
    towels = {
        match.group(): Span(match.start(), match.end())
        for match in _WORD.finditer(source.text, head.span.start, head.span.end)
    }
    longest = max(map(len, towels))
    t.at("towels", head.span, towels=len(towels), longest=longest)
    return towels, longest, [line for line in lines[1:] if line.value]


def arrangements(design: Token[str], towels: dict[str, Span], longest: int, t: Tracer) -> int:
    """ways[i] counts the ways to finish the design from stripe i on.

    Going from the end backwards, every ways[i + len(towel)] a towel needs is already known,
    so each position is settled once and shared by every arrangement that reaches it.
    """
    text = design.value
    base = design.span.start
    ways = [0] * len(text) + [1]
    for i in range(len(text) - 1, -1, -1):
        total = 0
        fits: list[Span] = []
        for size in range(1, min(longest, len(text) - i) + 1):
            piece = text[i : i + size]
            if piece in towels and ways[i + size]:
                total += ways[i + size]
                fits.append(towels[piece])
        ways[i] = total
        # The rest of the design, and the towels that can start it.
        t.at("cut", Span(base + i, design.span.end), *fits, position=i, ways=total)
    return ways[0]


def possible(source: Source, t: Tracer) -> int:
    towels, longest, designs = read(source, t)
    count = 0
    for design in designs:
        ways = arrangements(design, towels, longest, t)
        t.at("possible", design.span, ways=ways)
        if ways:
            count += 1
            t.at("count", design.span, possible=count)
        else:
            t.at("skip", design.span, possible=count)
    t.at("answer", possible=count)
    return count


def every_way(source: Source, t: Tracer) -> int:
    towels, longest, designs = read(source, t)
    total = 0
    for design in designs:
        ways = arrangements(design, towels, longest, t)
        total += ways
        t.at("add", design.span, ways=ways, total=total)
    t.at("answer", total=total)
    return total


TOWELS = Step("towels", "Read the towel patterns")
CUTS = Loop(
    "cuts", "From its last stripe back to the first", (Step("cut", "Ways to finish from here"),)
)

PART1 = Part(
    "Count the designs that some sequence of towels can reproduce exactly.",
    Flow(
        (
            TOWELS,
            Loop(
                "designs",
                "For each design",
                (
                    CUTS,
                    Branch(
                        "possible",
                        "Any way from the first stripe?",
                        yes=(Step("count", "Count the design"),),
                        no=(Step("skip", "Leave it out"),),
                    ),
                ),
            ),
            end("answer", "Designs that can be made"),
        )
    ),
    possible,
)

PART2 = Part(
    "Add up, over all designs, how many different towel sequences reproduce each one.",
    Flow(
        (
            TOWELS,
            Loop(
                "designs",
                "For each design",
                (CUTS, Step("add", "Add its ways from the first stripe")),
            ),
            end("answer", "Ways over all designs"),
        )
    ),
    every_way,
)

COLOURS = "wubrg"


def sample(seed: int = 19, towels: int = 14, designs: int = 40) -> str:
    """Towels of 1 to 4 stripes and designs built from them, with a few that cannot be made.

    No towel is a lone "g", so a random design with a "g" the towels cannot cover fails.
    """
    rng = random.Random(seed)
    pool: set[str] = set()
    while len(pool) < towels:
        towel = "".join(rng.choice(COLOURS) for _ in range(rng.randint(1, 4)))
        if towel != "g":
            pool.add(towel)
    names = sorted(pool)
    head = ", ".join(names)
    rows: list[str] = []
    while len(rows) < designs:
        if rng.random() < 0.7:
            rows.append("".join(rng.choice(names) for _ in range(rng.randint(3, 8))))
        else:
            rows.append("".join(rng.choice(COLOURS) for _ in range(rng.randint(8, 20))))
    text = head + "\n\n" + "\n".join(rows) + "\n"
    # Both outcomes of part 1 must appear; the generator above makes that all but certain.
    assert 0 < possible(Source(text), NullTracer()) < designs
    return text


DAY = Day(19, "Linen Layout", (PART1, PART2), sample)
