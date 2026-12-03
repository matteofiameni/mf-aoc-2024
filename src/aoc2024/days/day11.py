"""Day 11: Plutonian Pebbles. Equal engravings evolve alike: count them, never list them."""

import random
from collections import Counter

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer


def blink(source: Source, t: Tracer, times: int) -> int:
    line = next(source.lines())
    tokens = source.ints(line.span)
    stones: Counter[int] = Counter(token.value for token in tokens)
    # Only the first blink still sees the stones of the input; later engravings were never
    # written anywhere, so their events carry no span.
    origin: dict[int, list[Span]] = {}
    for token in tokens:
        origin.setdefault(token.value, []).append(token.span)
    t.at("read", *origin_spans(origin), stones=stones.total(), engravings=len(stones))
    for round_ in range(1, times + 1):
        after: Counter[int] = Counter()
        for value, count in stones.items():
            spans = origin.get(value, []) if round_ == 1 else []
            digits = str(value)
            t.at("even", *spans, blink=round_, engraving=value, stones=count)
            if len(digits) % 2 == 0:
                half = len(digits) // 2
                left, right = int(digits[:half]), int(digits[half:])
                after[left] += count
                after[right] += count
                t.at("split", *spans, left=left, right=right)
            else:
                t.at("zero", *spans)
                if value == 0:
                    after[1] += count
                    t.at("one", *spans, becomes=1)
                else:
                    after[value * 2024] += count
                    t.at("times", *spans, becomes=value * 2024)
        stones = after
        t.at("merge", line.span, blink=round_, stones=stones.total(), engravings=len(stones))
    total = stones.total()
    t.at("answer", stones=total)
    return total


def origin_spans(origin: dict[int, list[Span]]) -> list[Span]:
    return [span for spans in origin.values() for span in spans]


def short(source: Source, t: Tracer) -> int:
    return blink(source, t, 25)


def long(source: Source, t: Tracer) -> int:
    return blink(source, t, 75)


def flow(blinks: str) -> Flow:
    return Flow(
        (
            Step("read", "Group the stones by engraving"),
            Loop(
                "blinks",
                blinks,
                (
                    Loop(
                        "engravings",
                        "For each distinct engraving",
                        (
                            Branch(
                                "even",
                                "Even number of digits?",
                                yes=(Step("split", "Split it into two halves"),),
                                no=(
                                    Branch(
                                        "zero",
                                        "Is it 0?",
                                        yes=(Step("one", "It becomes 1"),),
                                        no=(Step("times", "Multiply it by 2024"),),
                                    ),
                                ),
                            ),
                        ),
                    ),
                    Step("merge", "Merge equal engravings"),
                ),
            ),
            end("answer", "Stones in the row"),
        )
    )


PART1 = Part(
    "Count the stones after 25 blinks, each blink rewriting every stone by its engraving.",
    flow("Blink 25 times"),
    short,
)

PART2 = Part(
    "Same rules, 75 blinks: far too many stones to list, but few distinct engravings.",
    flow("Blink 75 times"),
    long,
)


def sample(seed: int = 11, stones: int = 8) -> str:
    """One row of engravings of different lengths, with a 0 among them."""
    rng = random.Random(seed)
    values = [0, *(rng.randint(1, 10 ** rng.randint(1, 7)) for _ in range(stones - 1))]
    rng.shuffle(values)
    return " ".join(map(str, values)) + "\n"


DAY = Day(11, "Plutonian Pebbles", (PART1, PART2), sample)
