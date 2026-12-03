"""Day 7: Bridge Repair. Operators guessed backwards, from the target to the first number."""

import random
from collections.abc import Callable

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer

type Solver = Callable[[Source, Tracer], int]


def reachable(target: int, numbers: list[Token[int]], concat: bool, t: Tracer) -> bool:
    """Whether the numbers, combined left to right, can make the target.

    Working from the last number backwards prunes hard: subtracting needs a target larger
    than the number, dividing needs an exact quotient, un-joining needs matching digits.
    """
    last = numbers[-1]
    if len(numbers) == 1:
        return last.value == target
    rest = numbers[:-1]
    if target > last.value:
        t.at("undo", last.span, op="−", left=target - last.value)
        if reachable(target - last.value, rest, concat, t):
            return True
    if target % last.value == 0:
        t.at("undo", last.span, op="÷", left=target // last.value)
        if reachable(target // last.value, rest, concat, t):
            return True
    if concat:
        tail, whole = str(last.value), str(target)
        if len(whole) > len(tail) and whole.endswith(tail):
            left = int(whole[: -len(tail)])
            t.at("undo", last.span, op="‖", left=left)
            if reachable(left, rest, concat, t):
                return True
    return False


def calibrate(concat: bool) -> Solver:
    def run(source: Source, t: Tracer) -> int:
        total = 0
        for line in source.lines():
            target, *numbers = source.ints(line.span)
            t.at("read", line.span, target=target.value, numbers=len(numbers))
            fits = reachable(target.value, numbers, concat, t)
            t.at("fits", line.span)
            if fits:
                total += target.value
                t.at("add", target.span, total=total)
            else:
                t.at("skip", target.span, total=total)
        t.at("answer", total=total)
        return total

    return run


def flow(undo: str) -> Flow:
    return Flow(
        (
            Loop(
                "equations",
                "For each equation",
                (
                    Step("read", "Read the target and the numbers"),
                    Loop(
                        "search",
                        "From the last number, backtracking",
                        (Step("undo", undo),),
                    ),
                    Branch(
                        "fits",
                        "Did it get back to the first number?",
                        yes=(Step("add", "Add the target"),),
                        no=(Step("skip", "No operators fit: skip"),),
                    ),
                ),
            ),
            end("answer", "Total calibration result"),
        )
    )


PART1 = Part(
    "Add up the targets that some mix of + and × makes from their numbers, left to right.",
    flow("Undo a + or a × on the target"),
    calibrate(concat=False),
)

PART2 = Part(
    "Same total, with digit joining allowed as a third operator.",
    flow("Undo a +, a × or a join"),
    calibrate(concat=True),
)


def sample(seed: int = 7, rows: int = 40) -> str:
    """Equations of 3 to 7 numbers, mostly built with real operators, some off by a bit."""
    rng = random.Random(seed)
    lines: list[str] = []
    for _ in range(rows):
        numbers = [rng.randint(1, 99) for _ in range(rng.randint(3, 7))]
        value = numbers[0]
        for n in numbers[1:]:
            op = rng.choice("+*|" if rng.random() < 0.4 else "+*")
            value = value + n if op == "+" else value * n if op == "*" else int(f"{value}{n}")
        if rng.random() < 0.3:
            value += rng.randint(1, 9)
        lines.append(f"{value}: " + " ".join(map(str, numbers)))
    return "\n".join(lines) + "\n"


DAY = Day(7, "Bridge Repair", (PART1, PART2), sample)
