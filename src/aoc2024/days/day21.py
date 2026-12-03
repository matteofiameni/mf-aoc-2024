"""Day 21: Keypad Conundrum. Each move costs what the keypads above it pay, memoised per level."""

import random
from collections.abc import Callable

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

type Pad = dict[str, tuple[int, int]]

NUMERIC: Pad = {
    key: (row, col)
    for row, keys in enumerate(("789", "456", "123", " 0A"))
    for col, key in enumerate(keys)
}
ARROWS: Pad = {
    key: (row, col) for row, keys in enumerate((" ^A", "<v>")) for col, key in enumerate(keys)
}


def paths(pad: Pad, a: str, b: str) -> list[str]:
    """The shortest arm paths from `a` to `b`, ending with a press of A.

    Zig-zagging is never cheaper upstream, so only the two L-shaped paths compete, minus
    the one that would sweep over the gap.
    """
    (r1, c1), (r2, c2) = pad[a], pad[b]
    vertical = ("v" if r2 > r1 else "^") * abs(r2 - r1)
    horizontal = (">" if c2 > c1 else "<") * abs(c2 - c1)
    out: set[str] = set()
    if (r1, c2) != pad[" "]:
        out.add(horizontal + vertical + "A")
    if (r2, c1) != pad[" "]:
        out.add(vertical + horizontal + "A")
    return sorted(out)


def complexities(robots: int) -> Callable[[Source, Tracer], int]:
    """A solver for a chain of `robots` directional keypads between the human and the door."""

    def solver(source: Source, t: Tracer) -> int:
        # memo[(a, b, level)]: human presses to move from a to b and press b on the
        # directional keypad `level` steps above the human's own.
        memo: dict[tuple[str, str, int], int] = {}

        def move(a: str, b: str, level: int, span: Span) -> int:
            if level == 0:
                return 1  # the human presses the key directly
            key = (a, b, level)
            known = memo.get(key)
            t.at("known", span, move=f"{a}{b}", level=level)
            if known is not None:
                t.at("reuse", span, move=f"{a}{b}", level=level, cost=known)
                return known
            options = paths(ARROWS, a, b)
            t.at("expand", span, move=f"{a}{b}", level=level, paths=len(options))
            best = min(sequence(path, level - 1, span) for path in options)
            memo[key] = best
            return best

        def sequence(keys: str, level: int, span: Span) -> int:
            # Every arm starts on A and comes back to it, so sequences cost independently.
            return sum(move(a, b, level, span) for a, b in zip("A" + keys, keys, strict=False))

        total = 0
        for line in source.lines():
            if not line.value:
                continue
            presses = 0
            for i, (a, b) in enumerate(zip("A" + line.value, line.value, strict=False)):
                span = Span(line.span.start + i, line.span.start + i + 1)
                options = paths(NUMERIC, a, b)
                t.at("paths", span, key=b, paths=len(options))
                best = min(sequence(path, robots, span) for path in options)
                presses += best
                t.at("best", span, key=b, cost=best, presses=presses)
            value = source.ints(line.span)[0].value
            total += presses * value
            t.at("complexity", line.span, presses=presses, number=value, total=total)
        t.at("answer", total=total)
        return total

    return solver


def flow(levels: str) -> Flow:
    return Flow(
        (
            Loop(
                "codes",
                "For each door code",
                (
                    Loop(
                        "keys",
                        "For each key of the code",
                        (
                            Step("paths", "List the shortest arm paths to it"),
                            Loop(
                                "levels",
                                levels,
                                (
                                    Branch(
                                        "known",
                                        "Move already costed at this level?",
                                        yes=(Step("reuse", "Reuse its cost"),),
                                        no=(Step("expand", "Cost its paths one level up"),),
                                    ),
                                ),
                            ),
                            Step("best", "Keep the cheapest path"),
                        ),
                    ),
                    Step("complexity", "Add presses × numeric part"),
                ),
            ),
            end("answer", "Sum of the complexities"),
        )
    )


PART1 = Part(
    "Find the fewest presses that type each code through two robot-held arrow keypads.",
    flow("Up through 2 arrow keypads"),
    complexities(2),
)

PART2 = Part(
    "Same codes, but with 25 arrow keypads between the human and the door.",
    flow("Up through 25 arrow keypads"),
    complexities(25),
)


def sample(seed: int = 21, codes: int = 5) -> str:
    """Door codes of three digits and A, like the real list."""
    rng = random.Random(seed)
    return "".join(f"{''.join(rng.choices('0123456789', k=3))}A\n" for _ in range(codes))


DAY = Day(21, "Keypad Conundrum", (PART1, PART2), sample)
