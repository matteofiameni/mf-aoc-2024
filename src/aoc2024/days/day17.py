"""Day 17: Chronospatial Computer. A 3-bit machine, then register A rebuilt 3 bits at a time."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import NullTracer, Tracer

NAMES = ("adv", "bxl", "bst", "jnz", "bxc", "out", "bdv", "cdv")
JNZ, OUT = 3, 5


def load(source: Source, t: Tracer) -> tuple[list[Token[int]], list[Token[int]]]:
    """The three registers, then the program."""
    numbers = source.ints(Span(0, len(source.text)))
    registers, program = numbers[:3], numbers[3:]
    t.at(
        "load",
        *(token.span for token in registers),
        a=registers[0].value,
        b=registers[1].value,
        c=registers[2].value,
        length=len(program),
    )
    return registers, program


def run(program: list[Token[int]], a: int, b: int, c: int, t: Tracer) -> list[int]:
    out: list[int] = []
    pointer = 0
    while pointer + 1 < len(program):
        code, operand = program[pointer], program[pointer + 1]
        op, literal = code.value, operand.value
        spans = (code.span, operand.span)
        t.at("fetch", *spans, op=NAMES[op], operand=literal, pointer=pointer)
        # Operands 0-3 stand for themselves, 4-6 for a register; 7 never appears as a combo.
        combo = (0, 1, 2, 3, a, b, c, 0)[literal]
        t.at("jump", *spans)
        if op == JNZ:
            t.at("jnz", *spans, a=a, taken="yes" if a else "no")
            pointer = literal if a else pointer + 2
            continue
        t.at("print", *spans)
        if op == OUT:
            out.append(combo % 8)
            t.at("out", *spans, value=combo % 8, output=",".join(map(str, out)))
        else:
            match op:
                case 0:
                    a >>= combo
                case 1:
                    b ^= literal
                case 2:
                    b = combo % 8
                case 4:
                    b ^= c
                case 6:
                    b = a >> combo
                case _:
                    c = a >> combo
            t.at("compute", *spans, a=a, b=b, c=c)
        pointer += 2
    return out


def output(source: Source, t: Tracer) -> str:
    registers, program = load(source, t)
    a, b, c = (token.value for token in registers)
    answer = ",".join(map(str, run(program, a, b, c, t)))
    t.at("answer", output=answer)
    return answer


def quine(source: Source, t: Tracer) -> int:
    """The smallest A that makes the program print itself.

    The program loops shifting A right by three bits and prints one value per round from
    the low bits it still holds. So the last value printed depends on the top three bits of
    A only, the one before on the top six, and so on: A is built from the most significant
    digit down, keeping every digit that reproduces the tail of the program so far.
    """
    registers, program = load(source, t)
    _, b, c = (token.value for token in registers)
    values = [token.value for token in program]
    quiet = NullTracer()
    kept = [0]
    for i in range(len(program) - 1, -1, -1):
        tail = Span(program[i].span.start, program[-1].span.end)
        found: list[int] = []
        for prefix in kept:
            for digit in range(8):
                a = prefix * 8 + digit
                printed = run(program, a, b, c, quiet)
                t.at("try", tail, a=a, digit=digit, printed=",".join(map(str, printed)))
                if printed == values[i:]:
                    found.append(a)
                    t.at("keep", tail, kept=len(found))
                else:
                    t.at("drop", tail, kept=len(found))
        kept = found
        t.at("next", program[i].span, value=values[i], kept=len(kept))
    # A = 0 would stop at once and print one value only, so it never survives.
    if not kept:
        raise ValueError("no register value makes the program print itself")
    t.at("answer", a=min(kept))
    return min(kept)


LOAD = Step("load", "Read the registers and the program")

PART1 = Part(
    "Run the program and join everything it prints with commas.",
    Flow(
        (
            LOAD,
            Loop(
                "run",
                "While the pointer is inside the program",
                (
                    Step("fetch", "Read the opcode and its operand"),
                    Branch(
                        "jump",
                        "Is it jnz?",
                        yes=(Step("jnz", "Jump to the operand if A ≠ 0"),),
                        no=(
                            Branch(
                                "print",
                                "Is it out?",
                                yes=(Step("out", "Print the combo operand mod 8"),),
                                no=(Step("compute", "Shift or xor into a register"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Everything printed"),
        )
    ),
    output,
)

PART2 = Part(
    "Find the lowest value of register A that makes the program print its own code.",
    Flow(
        (
            LOAD,
            Loop(
                "values",
                "For each program value, last first",
                (
                    Loop(
                        "tries",
                        "For each kept A and digit 0 to 7",
                        (
                            Branch(
                                "try",
                                "Does A × 8 + digit print the tail?",
                                yes=(Step("keep", "Keep it"),),
                                no=(Step("drop", "Discard it"),),
                            ),
                        ),
                    ),
                    Step("next", "Move to the previous value"),
                ),
            ),
            end("answer", "Lowest A that prints the program"),
        )
    ),
    quine,
)


def program_text(a: int, program: list[int]) -> str:
    return (
        f"Register A: {a}\nRegister B: 0\nRegister C: 0\n\nProgram: {','.join(map(str, program))}\n"
    )


def sample(seed: int = 17) -> str:
    """A program of the puzzle's family: each round mixes the low bits of A, prints, shifts.

    Not every mix can print itself, so variants are drawn until the search succeeds.
    """
    rng = random.Random(seed)
    while True:
        x, y = rng.randrange(8), rng.randrange(8)
        mix = [[1, y], [4, rng.randrange(8)]]
        rng.shuffle(mix)
        body = [[2, 4], [1, x], [7, 5], *mix]
        body.insert(rng.randint(3, len(body)), [0, 3])
        program = [value for pair in [*body, [5, 5], [3, 0]] for value in pair]
        text = program_text(rng.randrange(8**7, 8**9), program)
        try:
            quine(Source(text), NullTracer())
        except ValueError:
            continue
        return text


DAY = Day(17, "Chronospatial Computer", (PART1, PART2), sample)
