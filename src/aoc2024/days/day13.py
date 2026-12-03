"""Day 13: Claw Contraption. Two buttons, one prize: a linear system solved by Cramer's rule."""

import random
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer

FAR = 10_000_000_000_000


@dataclass(frozen=True, slots=True)
class Machine:
    """Button A, button B and the prize, as six integers in reading order."""

    numbers: tuple[Token[int], ...]


def machines(source: Source) -> list[Machine]:
    found: list[Machine] = []
    pending: list[Token[int]] = []
    for line in source.lines():
        pending += source.ints(line.span)
        if len(pending) == 6:
            found.append(Machine(tuple(pending)))
            pending = []
    return found


def tokens(source: Source, t: Tracer, shift: int, limit: int | None) -> int:
    total = 0
    for machine in machines(source):
        ax, ay, bx, by, px, py = (token.value for token in machine.numbers)
        spans = [token.span for token in machine.numbers]
        t.at("read", *spans, ax=ax, ay=ay, bx=bx, by=by, px=px, py=py)
        if shift:
            px, py = px + shift, py + shift
            t.at("shift", *spans[4:], px=px, py=py)
        det = ax * by - ay * bx
        a_num, b_num = px * by - py * bx, ax * py - ay * px
        # Integer division only after checking divisibility keeps part 2 exact: a float
        # would round presses near 10^13 and accept wrong answers.
        exact = det != 0 and a_num % det == 0 and b_num % det == 0
        a, b = (a_num // det, b_num // det) if exact else (0, 0)
        t.at("cramer", *spans, a=a if exact else "-", b=b if exact else "-")
        fits = exact and a >= 0 and b >= 0 and (limit is None or (a <= limit and b <= limit))
        t.at("whole", *spans)
        if fits:
            total += 3 * a + b
            t.at("pay", *spans, cost=3 * a + b, total=total)
        else:
            reason = "no single answer" if det == 0 else "fraction" if not exact else "range"
            t.at("skip", *spans, reason=reason, total=total)
    t.at("answer", total=total)
    return total


def near(source: Source, t: Tracer) -> int:
    return tokens(source, t, 0, 100)


def far(source: Source, t: Tracer) -> int:
    return tokens(source, t, FAR, None)


READ = Step("read", "Read buttons A, B and the prize")
CRAMER = Step("cramer", "Solve for presses by Cramer's rule")
PAY = Step("pay", "Add 3 × A + B tokens")
SKIP = Step("skip", "No way to win: skip it")

PART1 = Part(
    "Spend the fewest tokens to win every prize reachable in at most 100 presses per button.",
    Flow(
        (
            Loop(
                "machines",
                "For each claw machine",
                (
                    READ,
                    CRAMER,
                    Branch("whole", "Whole presses, 0 to 100 each?", yes=(PAY,), no=(SKIP,)),
                ),
            ),
            end("answer", "Fewest tokens"),
        )
    ),
    near,
)

PART2 = Part(
    "Same, with every prize ten trillion units further away on both axes and no press limit.",
    Flow(
        (
            Loop(
                "machines",
                "For each claw machine",
                (
                    READ,
                    Step("shift", "Move the prize 10^13 further"),
                    CRAMER,
                    Branch("whole", "Whole, non-negative presses?", yes=(PAY,), no=(SKIP,)),
                ),
            ),
            end("answer", "Fewest tokens"),
        )
    ),
    far,
)


def sample(seed: int = 13, count: int = 15) -> str:
    """Machines winnable near, winnable only far away, or not at all."""
    rng = random.Random(seed)
    blocks: list[str] = []
    for i in range(count):
        # A below the diagonal and B above it: the far prize, on the diagonal, lies
        # between them, so its presses come out non-negative.
        ax, ay = rng.randint(40, 95), rng.randint(10, 39)
        bx, by = rng.randint(10, 39), rng.randint(40, 95)
        kind = i % 3
        if kind == 0:
            a, b = rng.randint(1, 100), rng.randint(1, 100)
            px, py = a * ax + b * bx, a * ay + b * by
        elif kind == 1:
            # Round the real presses that reach (FAR + ~10^4) on both axes, then move the
            # prize to wherever those whole presses land.
            tx, ty = FAR + rng.randint(5_000, 15_000), FAR + rng.randint(5_000, 15_000)
            det = ax * by - ay * bx
            a, b = (tx * by - ty * bx) // det, (ax * ty - ay * tx) // det
            px, py = a * ax + b * bx - FAR, a * ay + b * by - FAR
        else:
            px, py = rng.randint(1_000, 20_000), rng.randint(1_000, 20_000)
        blocks.append(
            f"Button A: X+{ax}, Y+{ay}\nButton B: X+{bx}, Y+{by}\nPrize: X={px}, Y={py}\n"
        )
    return "\n".join(blocks)


DAY = Day(13, "Claw Contraption", (PART1, PART2), sample)
