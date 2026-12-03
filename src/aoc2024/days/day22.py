"""Day 22: Monkey Market. All buyers' generators run at once, side by side in one integer."""

import random
import sys
from array import array

from ..engine.day import Day, Part
from ..engine.flow import Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer

STEPS = 2000
SECRET = (1 << 24) - 1
# Each buyer gets a 64-bit lane of one big integer. The widest value a lane ever holds is
# a secret times the reciprocal of 10 below (48 bits), so nothing spills into the next lane
# and one shift or mask of the big integer works on every buyer at once.
LANE = 8  # bytes
ORDER = sys.byteorder  # array("Q") reads machine order
# floor(v / 10) == (v * TENTH) >> 27 for every v below 2**24, without a division per lane.
TENTH, TENTH_SHIFT = 0xCCCCCD, 27
# A pattern is the last four price changes, each in -9..9 stored as 0..18 in 5 bits.
KEY_BITS = 20


def fill(value: int, lanes: int) -> int:
    """The same value in every lane."""
    return int.from_bytes(value.to_bytes(LANE, ORDER) * lanes, ORDER)


def pack(values: list[int]) -> int:
    return int.from_bytes(b"".join(value.to_bytes(LANE, ORDER) for value in values), ORDER)


def unpack(packed: int, lanes: int) -> array[int]:
    out = array("Q")
    out.frombytes(packed.to_bytes(LANE * lanes, ORDER))
    return out


def evolve(packed: int, secret: int) -> int:
    """One step of every generator: mix in a shift, then prune to 24 bits, three times.

    A right shift pulls the next lane's low bits in at the top, so it is masked too.
    """
    packed ^= (packed << 6) & secret
    packed ^= (packed >> 5) & secret
    return packed ^ ((packed << 11) & secret)


def read(source: Source, t: Tracer) -> tuple[list[Token[str]], int]:
    buyers = [line for line in source.lines() if line.value]
    packed = pack([int(line.value) for line in buyers])
    t.at("pack", *(line.span for line in buyers), buyers=len(buyers))
    return buyers, packed


def secrets(source: Source, t: Tracer) -> int:
    buyers, packed = read(source, t)
    secret = fill(SECRET, len(buyers))
    for step in range(1, STEPS + 1):
        packed = evolve(packed, secret)
        t.at("evolve", step=step, first_buyer=packed & SECRET)
    total = 0
    for line, value in zip(buyers, unpack(packed, len(buyers)), strict=True):
        total += value
        t.at("add", line.span, seed=int(line.value), secret=value, total=total)
    t.at("answer", total=total)
    return total


def pattern(key: int) -> str:
    return ",".join(str((key >> shift & 31) - 9) for shift in (15, 10, 5, 0))


def bananas(source: Source, t: Tracer) -> int:
    buyers, packed = read(source, t)
    lanes = len(buyers)
    secret, quotient = fill(SECRET, lanes), fill((1 << 21) - 1, lanes)
    nine, window = fill(9, lanes), fill((1 << KEY_BITS) - 1, lanes)

    def prices(packed: int) -> int:
        # The quotient's shift drags bits of the next lane down: the mask keeps 21 bits.
        return packed - (((packed * TENTH) >> TENTH_SHIFT) & quotient) * 10

    price = prices(packed)
    key = 0
    keys: list[bytes] = []
    sold: list[bytes] = []
    for step in range(1, STEPS + 1):
        packed = evolve(packed, secret)
        now = prices(packed)
        # change + 9 is never negative, so no lane borrows from its neighbour.
        key = ((key << 5) | (now + nine - price)) & window
        price = now
        if step >= 4:  # four changes need five prices
            keys.append(key.to_bytes(LANE * lanes, ORDER))
            sold.append(price.to_bytes(LANE * lanes, ORDER))
        t.at("evolve", step=step, first_price=price & 15)
    # Step-major tables: buyer b's history is every lanes-th entry from b.
    key_table, price_table = array("Q"), array("Q")
    key_table.frombytes(b"".join(keys))
    price_table.frombytes(b"".join(sold))
    del keys, sold

    totals = [0] * (1 << KEY_BITS)
    for b, line in enumerate(buyers):
        # A dict built backwards keeps the earliest price of each pattern: the monkey sells
        # the first time it sees the pattern, and later sightings must not count.
        first = dict(
            zip(reversed(key_table[b::lanes]), reversed(price_table[b::lanes]), strict=True)
        )
        t.at("first", line.span, buyer=b + 1, patterns=len(first))
        for k, p in first.items():
            totals[k] += p
        t.at("credit", line.span, bananas=sum(first.values()))
    best = max(range(len(totals)), key=totals.__getitem__)
    t.at("best", pattern=pattern(best), bananas=totals[best])
    t.at("answer", bananas=totals[best])
    return totals[best]


PACK = Step("pack", "Pack all secrets into one integer")

PART1 = Part(
    "Run every buyer's secret number 2000 steps forward and add up where they land.",
    Flow(
        (
            PACK,
            Loop("steps", "2000 times", (Step("evolve", "Mix and prune every lane at once"),)),
            Loop("buyers", "For each buyer", (Step("add", "Add its 2000th secret"),)),
            end("answer", "Sum of the 2000th secrets"),
        )
    ),
    secrets,
)

PART2 = Part(
    "Pick the run of four price changes that earns the most bananas over all buyers.",
    Flow(
        (
            PACK,
            Loop(
                "steps",
                "2000 times",
                (Step("evolve", "Step every lane; note price and changes"),),
            ),
            Loop(
                "buyers",
                "For each buyer",
                (
                    Step("first", "Keep each pattern's first price"),
                    Step("credit", "Add them to the pattern totals"),
                ),
            ),
            Step("best", "Pick the pattern with most bananas"),
            end("answer", "Most bananas"),
        )
    ),
    bananas,
)


def sample(seed: int = 22, buyers: int = 60) -> str:
    """Initial secrets below 2**24, one buyer per line."""
    rng = random.Random(seed)
    return "".join(f"{rng.randint(1, SECRET)}\n" for _ in range(buyers))


DAY = Day(22, "Monkey Market", (PART1, PART2), sample)
