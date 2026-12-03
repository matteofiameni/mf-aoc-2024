"""Day 3: Mull It Over. Multiplications hidden in corrupted memory, read by a hand-made scanner."""

import random
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

MUL, DO, DONT = "mul(", "do()", "don't()"


@dataclass(frozen=True, slots=True)
class Call:
    """What the scanner read after "mul(": the operands, or why it stopped."""

    x: int | None
    y: int | None
    end: int
    problem: str


def number(text: str, at: int, stop: str) -> tuple[int | None, int]:
    """Reads 1 to 3 digits followed by `stop`. Returns the value and where reading ended."""
    digits = 0
    while digits < 3 and at + digits < len(text) and text[at + digits].isdigit():
        digits += 1
    if digits == 0:
        return None, at
    if at + digits >= len(text) or text[at + digits] != stop:
        return None, at + digits
    return int(text[at : at + digits]), at + digits + 1


def call(text: str, at: int) -> Call:
    """Reads "X,Y)" from `at`, just after "mul("."""
    x, after = number(text, at, ",")
    if x is None:
        return Call(None, None, max(after, at + 1), "no X,")
    y, after = number(text, after, ")")
    if y is None:
        return Call(x, None, max(after, at + 1), "no Y)")
    return Call(x, y, after, "")


def multiply(source: Source, t: Tracer, switches: bool) -> int:
    text = source.text
    total = 0
    enabled = True
    at = 0
    while True:
        # The next instruction is the nearest of the words the scanner knows.
        words = (MUL, DO, DONT) if switches else (MUL,)
        found = [(text.find(word, at), word) for word in words]
        found = [(where, word) for where, word in found if where >= 0]
        if not found:
            break
        where, word = min(found)
        span = Span(where, where + len(word))
        t.at("find", span, word=word.rstrip("("), offset=where)
        if switches:
            t.at("switch", span)
            if word != MUL:
                enabled = word == DO
                t.at("toggle", span, enabled=str(enabled).lower())
                at = span.end
                continue
        read = call(text, span.end)
        t.at("read", Span(where, read.end), x=read.x or "?", y=read.y or "?")
        whole = Span(where, read.end)
        t.at("valid", whole)
        if read.x is not None and read.y is not None and enabled:
            total += read.x * read.y
            t.at("add", whole, product=read.x * read.y, total=total)
            at = read.end
        else:
            reason = read.problem or "disabled"
            t.at("skip", whole, reason=reason, total=total)
            # A malformed call resumes right after "mul(": a new one may start inside it.
            at = span.end if read.problem else read.end
    t.at("answer", total=total)
    return total


def plain(source: Source, t: Tracer) -> int:
    return multiply(source, t, switches=False)


def switched(source: Source, t: Tracer) -> int:
    return multiply(source, t, switches=True)


READ = Step("read", "Read up to 3 digits, ',', up to 3 digits, ')'")
ADD = Step("add", "Add X × Y")
SKIP = Step("skip", "Skip it and keep scanning")

PART1 = Part(
    "Add up the products of every well formed mul(X,Y) in the memory.",
    Flow(
        (
            Loop(
                "scan",
                'Until no "mul(" is left',
                (
                    Step("find", 'Find the next "mul("'),
                    READ,
                    Branch("valid", "Well formed?", yes=(ADD,), no=(SKIP,)),
                ),
            ),
            end("answer", "Sum of the products"),
        )
    ),
    plain,
)

PART2 = Part(
    "Same sum, but don't() turns the multiplications off until the next do().",
    Flow(
        (
            Loop(
                "scan",
                "Until no instruction is left",
                (
                    Step("find", 'Find the next "mul(", "do()" or "don\'t()"'),
                    Branch(
                        "switch",
                        "Is it a switch?",
                        yes=(Step("toggle", "Turn multiplications on or off"),),
                        no=(
                            READ,
                            Branch("valid", "Well formed, and turned on?", yes=(ADD,), no=(SKIP,)),
                        ),
                    ),
                ),
            ),
            end("answer", "Sum of the enabled products"),
        )
    ),
    switched,
)

NOISE = "!@#$%^&*()[]{}<>?/;:'+-_ ,.whyselctfromu"


def sample(seed: int = 3, lines: int = 4, width: int = 360) -> str:
    """Corrupted memory with valid calls, broken ones and switches."""
    rng = random.Random(seed)
    rows: list[str] = []
    for _ in range(lines):
        row = ""
        while len(row) < width:
            roll = rng.random()
            if roll < 0.12:
                row += f"mul({rng.randint(1, 999)},{rng.randint(1, 999)})"
            elif roll < 0.17:
                row += rng.choice(("mul(4*", "mul(12,", "mul ( 2,3)", "mul(1234,5)", "mul(6,9!"))
            elif roll < 0.19:
                row += rng.choice((DO, DONT))
            else:
                row += rng.choice(NOISE)
        rows.append(row)
    return "\n".join(rows) + "\n"


DAY = Day(3, "Mull It Over", (PART1, PART2), sample)
