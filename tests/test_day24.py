import random

from aoc2024.days.day24 import DAY, OPS
from aoc2024.engine.day import solve

# A two-bit adder adding 3 and 1, gates listed out of order.
ADDER = """\
x00: 1
x01: 1
y00: 1
y01: 0

h01 AND c00 -> t01
t01 OR b01 -> z02
h01 XOR c00 -> z01
x00 XOR y00 -> z00
x01 XOR y01 -> h01
x00 AND y00 -> c00
x01 AND y01 -> b01
"""

type Gates = list[tuple[str, str, str, str]]


def test_simulation() -> None:
    assert solve(DAY.parts[0], ADDER).answer == 4


def parse(text: str) -> tuple[int, Gates]:
    bits = sum(line.startswith("x") and ":" in line for line in text.splitlines())
    gates: Gates = []
    for line in text.splitlines():
        if "->" in line:
            a, op, b, _, out = line.split()
            gates.append((a, op, b, out))
    return bits, gates


def adds(gates: Gates, bits: int, rng: random.Random) -> bool:
    """Whether the circuit computes x + y on random inputs, never looping."""
    for _ in range(30):
        x, y = rng.getrandbits(bits), rng.getrandbits(bits)
        values = {f"x{i:02d}": x >> i & 1 for i in range(bits)}
        values |= {f"y{i:02d}": y >> i & 1 for i in range(bits)}
        pending = gates
        while pending:
            waiting = [g for g in pending if g[0] not in values or g[2] not in values]
            if len(waiting) == len(pending):
                return False
            for a, op, b, out in pending:
                if a in values and b in values:
                    values[out] = OPS[op](values[a], values[b])
            pending = waiting
        z = sum(values[f"z{i:02d}"] << i for i in range(bits + 1))
        if z != x + y:
            return False
    return True


def pairings(wires: list[str]) -> list[list[tuple[str, str]]]:
    if not wires:
        return [[]]
    first, rest = wires[0], wires[1:]
    out: list[list[tuple[str, str]]] = []
    for other in rest:
        remaining = [w for w in rest if w != other]
        out += [[(first, other), *tail] for tail in pairings(remaining)]
    return out


def test_marked_wires_unswap_into_an_adder() -> None:
    text = DAY.sample()
    bits, gates = parse(text)
    rng = random.Random(0)
    assert not adds(gates, bits, rng)
    marked = str(solve(DAY.parts[1], text).answer).split(",")
    assert len(marked) == 8
    working = 0
    for pairs in pairings(marked):
        swap = dict(pairs) | {b: a for a, b in pairs}
        fixed = [(a, op, b, swap.get(out, out)) for a, op, b, out in gates]
        working += adds(fixed, bits, rng)
    assert working == 1  # exactly one way to pair them up restores the adder
