"""Day 24: Crossed Wires. Simulate the gates, then spot swapped wires by the rules of an adder."""

import random
from collections.abc import Callable
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import Tracer

OPS: dict[str, Callable[[int, int], int]] = {
    "AND": lambda a, b: a & b,
    "OR": lambda a, b: a | b,
    "XOR": lambda a, b: a ^ b,
}


@dataclass(frozen=True, slots=True)
class Gate:
    a: str
    op: str
    b: str
    out: str
    span: Span


def read(source: Source) -> tuple[list[Token[str]], list[Gate]]:
    wires: list[Token[str]] = []
    gates: list[Gate] = []
    for line in source.lines():
        if ":" in line.value:
            wires.append(line)
        elif "->" in line.value:
            a, op, b, _, out = line.value.split()
            gates.append(Gate(a, op, b, out, line.span))
    return wires, gates


def simulate(source: Source, t: Tracer) -> int:
    wires, gates = read(source)
    values: dict[str, int] = {}
    for line in wires:
        name, bit = line.value.split(": ")
        values[name] = int(bit)
        t.at("set", line.span, wire=name, bit=int(bit))
    pending = gates
    sweep = 0
    while pending:
        sweep += 1
        waiting: list[Gate] = []
        for gate in pending:
            ready = gate.a in values and gate.b in values
            t.at("ready", gate.span, gate=f"{gate.a} {gate.op} {gate.b}", sweep=sweep)
            if ready:
                values[gate.out] = OPS[gate.op](values[gate.a], values[gate.b])
                t.at("fire", gate.span, wire=gate.out, bit=values[gate.out])
            else:
                waiting.append(gate)
                t.at("wait", gate.span, waiting=len(waiting))
        if len(waiting) == len(pending):
            raise ValueError("the gates form a loop")
        pending = waiting
    source_of = {gate.out: gate.span for gate in gates}
    number = 0
    # Most significant bit first, so the number grows one binary digit per z wire.
    for name in sorted((name for name in values if name.startswith("z")), reverse=True):
        number = number * 2 + values[name]
        t.at("bit", source_of[name], wire=name, bit=values[name], number=number)
    t.at("answer", number=number)
    return number


def swapped(source: Source, t: Tracer) -> str:
    _, gates = read(source)
    readers: dict[str, list[Gate]] = {}
    for gate in gates:
        readers.setdefault(gate.a, []).append(gate)
        readers.setdefault(gate.b, []).append(gate)
    last = max(gate.out for gate in gates if gate.out.startswith("z"))
    t.at("index", wires=len(readers), last_z=last)
    # In a ripple-carry adder bit i is z = (x ^ y) ^ carry and the next carry is
    # (x & y) | ((x ^ y) & carry). Every gate that breaks one of the shapes below sits on
    # a swapped wire; the first bit (a half adder) and the final carry are the exceptions.
    marked: set[str] = set()

    def mark(node: str, gate: Gate, rule: str, *spans: Span) -> None:
        marked.add(gate.out)
        t.at(node, gate.span, *spans, wire=gate.out, rule=rule, marked=len(marked))

    for gate in gates:
        inner = gate.a[0] not in "xy" and gate.b[0] not in "xy"
        feeds = readers.get(gate.out, [])
        z_bad = gate.out.startswith("z") and gate.op != "XOR" and gate.out != last
        t.at("zbit", gate.span, gate=f"{gate.a} {gate.op} {gate.b} -> {gate.out}")
        if z_bad:
            mark("zflag", gate, "z from " + gate.op)
        inner_bad = gate.op == "XOR" and inner and not gate.out.startswith("z")
        t.at("inner", gate.span)
        if inner_bad:
            mark("innerflag", gate, "carry XOR off z")
        not_or = [r.span for r in feeds if r.op != "OR"]
        and_bad = gate.op == "AND" and "x00" not in (gate.a, gate.b) and bool(not_or)
        t.at("andout", gate.span, *(r.span for r in feeds))
        if and_bad:
            mark("andflag", gate, "AND not into OR", *not_or)
        into_or = [r.span for r in feeds if r.op == "OR"]
        xor_bad = gate.op == "XOR" and bool(into_or)
        t.at("xorout", gate.span, *(r.span for r in feeds))
        if xor_bad:
            mark("xorflag", gate, "XOR into OR", *into_or)
    answer = ",".join(sorted(marked))
    t.at("answer", wires=answer)
    return answer


PART1 = Part(
    "Let the gates settle and read the z wires as one binary number.",
    Flow(
        (
            Loop("wires", "For each starting wire", (Step("set", "Set its bit"),)),
            Loop(
                "sweeps",
                "Until every gate has fired",
                (
                    Loop(
                        "gates",
                        "For each gate still waiting",
                        (
                            Branch(
                                "ready",
                                "Are both inputs known?",
                                yes=(Step("fire", "Compute AND, OR or XOR"),),
                                no=(Step("wait", "Wait for the next sweep"),),
                            ),
                        ),
                    ),
                ),
            ),
            Loop("zs", "For each z wire, highest first", (Step("bit", "Append its bit"),)),
            end("answer", "The z number"),
        )
    ),
    simulate,
)

PART2 = Part(
    "The gates should add x and y; name the eight wires whose outputs were swapped.",
    Flow(
        (
            Step("index", "Index the gates reading each wire"),
            Loop(
                "check",
                "For each gate",
                (
                    Branch(
                        "zbit",
                        "Writes a z bit, but is not an XOR?",
                        yes=(Step("zflag", "Mark it: sums come from XOR"),),
                    ),
                    Branch(
                        "inner",
                        "XOR of inner wires, not to a z bit?",
                        yes=(Step("innerflag", "Mark it: that XOR makes a sum"),),
                    ),
                    Branch(
                        "andout",
                        "AND feeding anything but an OR?",
                        yes=(Step("andflag", "Mark it: carries meet in an OR"),),
                    ),
                    Branch(
                        "xorout",
                        "XOR feeding an OR?",
                        yes=(Step("xorflag", "Mark it: an XOR never feeds an OR"),),
                    ),
                ),
            ),
            end("answer", "Marked wires, sorted"),
        )
    ),
    swapped,
)


@dataclass(frozen=True, slots=True)
class Bit:
    """The wires of one full adder: x ^ y, x & y, (x ^ y) & carry in, and the carry out."""

    half: str
    both: str
    through: str
    carry: str


def adder(bits: int, rng: random.Random) -> tuple[list[tuple[str, str, str, str]], list[Bit]]:
    """A ripple-carry adder of `bits` bits as (a, op, b, out), inner wires named at random."""
    letters = "abcdefghjkmnpqrstvw"  # no x, y or z: those name the ports
    taken: set[str] = set()

    def fresh() -> str:
        while True:
            name = "".join(rng.choices(letters, k=3))
            if name not in taken:
                taken.add(name)
                return name

    carry = fresh()
    gates = [("x00", "XOR", "y00", "z00"), ("x00", "AND", "y00", carry)]
    roles = [Bit("z00", carry, "", carry)]  # a half adder: no carry in, nothing goes through
    for i in range(1, bits):
        x, y, z = f"x{i:02d}", f"y{i:02d}", f"z{i:02d}"
        half, both, through = fresh(), fresh(), fresh()
        out = f"z{bits:02d}" if i == bits - 1 else fresh()
        gates += [
            (x, "XOR", y, half),
            (x, "AND", y, both),
            (half, "XOR", carry, z),
            (half, "AND", carry, through),
            (through, "OR", both, out),
        ]
        roles.append(Bit(half, both, through, out))
        carry = out
    return gates, roles


def sample(seed: int = 24, bits: int = 8) -> str:
    """An 8-bit ripple-carry adder with four pairs of gate outputs swapped.

    Each swap is of a kind the rules catch, and none closes a loop: a sum with its own
    carry out, a sum with its carry-through AND, the two halves of x and y, and a sum with
    the x AND y of the same bit.
    """
    rng = random.Random(seed)
    gates, roles = adder(bits, rng)
    # Inner bits only: bit 0 is a half adder and the last carry is the top z wire.
    first, second, third, fourth = rng.sample(range(1, bits - 1), 4)
    pairs = [
        (f"z{first:02d}", roles[first].carry),
        (f"z{second:02d}", roles[second].through),
        (roles[third].half, roles[third].both),
        (f"z{fourth:02d}", roles[fourth].both),
    ]
    swap = dict(pairs) | {right: left for left, right in pairs}
    lines = [f"{port}{i:02d}: {rng.randint(0, 1)}" for port in "xy" for i in range(bits)]
    rewired = [(a, op, b, swap.get(out, out)) for a, op, b, out in gates]
    rng.shuffle(rewired)
    lines.append("")
    for a, op, b, out in rewired:
        left, right = (a, b) if rng.random() < 0.5 else (b, a)
        lines.append(f"{left} {op} {right} -> {out}")
    return "\n".join(lines) + "\n"


DAY = Day(24, "Crossed Wires", (PART1, PART2), sample)
