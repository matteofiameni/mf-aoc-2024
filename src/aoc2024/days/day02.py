"""Day 2: Red-Nosed Reports. A report is safe when its levels move steadily one way."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer


def first_fault(levels: list[Token[int]]) -> int | None:
    """Index of the first pair that breaks the rule, or None when the report is safe."""
    if len(levels) < 2:
        return None
    rising = levels[1].value > levels[0].value
    for i in range(len(levels) - 1):
        step = levels[i + 1].value - levels[i].value
        if not (1 <= (step if rising else -step) <= 3):
            return i
    return None


def safe(source: Source, t: Tracer) -> int:
    count = 0
    for line in source.lines():
        levels = source.ints(line.span)
        rising = len(levels) > 1 and levels[1].value > levels[0].value
        ok = True
        for i in range(len(levels) - 1):
            a, b = levels[i], levels[i + 1]
            step = b.value - a.value
            t.at("pair", a.span, b.span, left=a.value, right=b.value, step=step)
            if 1 <= (step if rising else -step) <= 3:
                t.at("next", a.span, b.span)
            else:
                t.at("unsafe", a.span, b.span, safe=count)
                ok = False
                break
        if ok:
            count += 1
            t.at("count", line.span, safe=count)
    t.at("answer", safe=count)
    return count


def dampened(source: Source, t: Tracer) -> int:
    count = 0
    for line in source.lines():
        levels = source.ints(line.span)
        fault = first_fault(levels)
        t.at("check", line.span, levels=len(levels))
        if fault is None:
            count += 1
            t.at("safe", line.span, safe=count)
            continue
        # Only a level next to the first fault can fix it, or the first level, which
        # decides the direction. Trying those three is enough.
        fixed = False
        for drop in sorted({0, fault, fault + 1}):
            rest = levels[:drop] + levels[drop + 1 :]
            t.at("drop", levels[drop].span, dropped=levels[drop].value)
            if first_fault(rest) is None:
                fixed = True
                break
        t.at("fixed", line.span)
        if fixed:
            count += 1
            t.at("count", line.span, safe=count)
        else:
            t.at("reject", line.span, safe=count)
    t.at("answer", safe=count)
    return count


PART1 = Part(
    "Count the reports whose levels all rise, or all fall, by 1 to 3 at each step.",
    Flow(
        (
            Loop(
                "reports",
                "For each report",
                (
                    Loop(
                        "pairs",
                        "For each pair of neighbouring levels",
                        (
                            Branch(
                                "pair",
                                "Same direction, and 1 to 3 apart?",
                                yes=(Step("next", "Go on to the next pair"),),
                                no=(Step("unsafe", "Unsafe: stop reading the report"),),
                            ),
                        ),
                    ),
                    Step("count", "Every pair passed: count the report"),
                ),
            ),
            end("answer", "Safe reports"),
        )
    ),
    safe,
)

PART2 = Part(
    "Count the reports that are safe, or become safe when one level is removed.",
    Flow(
        (
            Loop(
                "reports",
                "For each report",
                (
                    Branch(
                        "check",
                        "Is it safe as it is?",
                        yes=(Step("safe", "Count it"),),
                        no=(
                            Loop(
                                "drops",
                                "Around the first fault",
                                (Step("drop", "Remove one level and check again"),),
                            ),
                            Branch(
                                "fixed",
                                "Did a removal make it safe?",
                                yes=(Step("count", "Count it"),),
                                no=(Step("reject", "Leave it out"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Safe reports with the dampener"),
        )
    ),
    dampened,
)


def sample(seed: int = 2, rows: int = 50) -> str:
    """Reports of 5 to 8 levels: steady ones, some with one bad level, some broken."""
    rng = random.Random(seed)
    lines: list[str] = []
    for _ in range(rows):
        size = rng.randint(5, 8)
        sign = rng.choice((1, -1))
        level = rng.randint(30, 70)
        levels = [level]
        for _ in range(size - 1):
            level += sign * rng.randint(1, 3)
            levels.append(level)
        roll = rng.random()
        if roll < 0.3:
            at = rng.randrange(size)
            levels[at] += rng.choice((-5, 4, 0))
        elif roll < 0.5:
            for _ in range(2):
                levels[rng.randrange(size)] += rng.choice((-6, 5))
        lines.append(" ".join(map(str, levels)))
    return "\n".join(lines) + "\n"


DAY = Day(2, "Red-Nosed Reports", (PART1, PART2), sample)
